using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Net.Http;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;

namespace PopulationAnalytics.WinForms
{
    public partial class Form1 : Form
    {
        private readonly HttpClient http = new HttpClient
        {
            BaseAddress = new Uri("http://127.0.0.1:8000/"),
            Timeout = TimeSpan.FromSeconds(15)
        };
        private readonly CancellationTokenSource lifetime = new CancellationTokenSource();
        private Process ownedServer;
        private string projectRoot;
        private bool ready;
        private bool connecting;
        private readonly object logLock = new object();
        private static string LogPath
        {
            get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                      "population_analytics_server.log"); }
        }

        private void LogServerLine(string line)
        {
            if (string.IsNullOrEmpty(line)) return;
            try
            {
                lock (logLock) File.AppendAllText(LogPath, line + Environment.NewLine, Encoding.UTF8);
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }

        public Form1()
        {
            InitializeComponent();
        }

        private static string FindProjectRoot()
        {
            foreach (string start in new[] { AppDomain.CurrentDomain.BaseDirectory, Environment.CurrentDirectory })
            {
                var dir = new DirectoryInfo(start);
                while (dir != null)
                {
                    if (File.Exists(Path.Combine(dir.FullName, "data", "population.csv")) &&
                        File.Exists(Path.Combine(dir.FullName, "src", "service.py")))
                        return dir.FullName;
                    dir = dir.Parent;
                }
            }
            throw new DirectoryNotFoundException("Не найдена папка проекта с data/population.csv и src/service.py.");
        }

        private async void Form1_Shown(object sender, EventArgs e)
        {
            try
            {
                projectRoot = FindProjectRoot();
                var countries = Country.Load(Path.Combine(projectRoot, "data", "population.csv"));
                if (countries.Count == 0) throw new InvalidDataException("Список стран пуст.");
                countryBox.DisplayMember = "Display";
                // Country is internal, but Display has a public getter for WinForms binding.
                countryBox.DataSource = countries;
                var sweden = countries.FirstOrDefault(c => c.Code == "SWE");
                if (sweden != null) countryBox.SelectedItem = sweden;
                UpdateCountry();
                await ConnectAsync();
            }
            catch (Exception ex)
            {
                SetStatus(ex.Message, false);
                MessageBox.Show(this, ex.Message, "Ошибка загрузки", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private Country SelectedCountry { get { return countryBox.SelectedItem as Country; } }

        private void UpdateCountry()
        {
            var country = SelectedCountry;
            if (country == null) return;
            regionBox.Text = country.Region;
            yearBox.Minimum = Math.Max(1965, country.FirstYear + 5);
            yearBox.Maximum = country.LastYear;
            yearBox.Value = country.LastYear;
            forecastGrid.Rows.Clear();
            predictButton.Enabled = ready;
        }

        private void CountryBox_SelectedIndexChanged(object sender, EventArgs e)
        {
            UpdateCountry();
        }

        private void HistoricalBox_CheckedChanged(object sender, EventArgs e)
        {
            yearBox.Enabled = historicalBox.Checked;
            if (!historicalBox.Checked && SelectedCountry != null)
                yearBox.Value = SelectedCountry.LastYear;
        }

        private void SetStatus(string text, bool ok)
        {
            if (IsDisposed || Disposing) return;
            statusLabel.Text = text;
            statusLabel.ForeColor = ok ? Color.DarkGreen : Color.DarkRed;
        }

        private async Task<bool> IsServerReady()
        {
            try
            {
                using (var timeout = CancellationTokenSource.CreateLinkedTokenSource(lifetime.Token))
                {
                    timeout.CancelAfter(1200);
                    using (var response = await http.GetAsync("health", timeout.Token))
                    {
                        if (!response.IsSuccessStatusCode) return false;
                        string body = await response.Content.ReadAsStringAsync();
                        var health = new JavaScriptSerializer().Deserialize<HealthResponse>(body);
                        return health != null && health.status == "ok" && health.rows > 0;
                    }
                }
            }
            catch (Exception) { return false; }
        }

        private string FindPython()
        {
            string local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string[] candidates = {
                Path.Combine(local, "population_analytics_venv", "Scripts", "python.exe"),
                Path.Combine(projectRoot, ".venv", "Scripts", "python.exe")
            };
            string python = candidates.FirstOrDefault(File.Exists);
            if (python == null)
                throw new FileNotFoundException("Не найдено окружение Python. Создайте population_analytics_venv по инструкции README.");
            return python;
        }

        private async Task ConnectAsync()
        {
            if (connecting) return;
            connecting = true;
            ready = false;
            predictButton.Enabled = false;
            reconnectButton.Enabled = false;
            try
            {
                SetStatus("Проверка сервера…", true);
                if (await IsServerReady()) { ready = true; return; }
                if (ownedServer == null || ownedServer.HasExited)
                {
                    if (ownedServer != null) ownedServer.Dispose();
                    var start = new ProcessStartInfo
                    {
                        FileName = FindPython(),
                        Arguments = "-m uvicorn src.service:app --host 127.0.0.1 --port 8000",
                        WorkingDirectory = projectRoot,
                        UseShellExecute = false,
                        CreateNoWindow = true,
                        RedirectStandardOutput = true,
                        RedirectStandardError = true
                    };
                    var process = new Process { StartInfo = start };
                    try { process.Start(); }
                    catch { process.Dispose(); throw; }
                    ownedServer = process;
                    ownedServer.OutputDataReceived += (s, e) => LogServerLine(e.Data);
                    ownedServer.ErrorDataReceived += (s, e) => LogServerLine(e.Data);
                    // Drain both streams so the child cannot block on a full pipe.
                    ownedServer.BeginOutputReadLine();
                    ownedServer.BeginErrorReadLine();
                }
                SetStatus("Запуск Python-сервера…", true);
                for (int i = 0; i < 50; i++)
                {
                    lifetime.Token.ThrowIfCancellationRequested();
                    if (await IsServerReady()) { ready = true; return; }
                    if (ownedServer.HasExited)
                        throw new InvalidOperationException("Сервер завершился. Журнал: " + LogPath);
                    await Task.Delay(500, lifetime.Token);
                }
                throw new TimeoutException("Сервер не ответил. Проверьте порт 8000 и окружение Python.");
            }
            catch (OperationCanceledException) { }
            catch (Exception ex) { SetStatus(ex.Message, false); }
            finally
            {
                connecting = false;
                if (!IsDisposed && !Disposing)
                {
                    reconnectButton.Enabled = true;
                    predictButton.Enabled = ready && SelectedCountry != null;
                    if (ready) SetStatus("Сервер подключён", true);
                }
            }
        }

        private async void ReconnectButton_Click(object sender, EventArgs e)
        {
            await ConnectAsync();
        }

        private async void PredictButton_Click(object sender, EventArgs e)
        {
            var country = SelectedCountry;
            if (!ready || country == null) return;
            predictButton.Enabled = false;
            try
            {
                SetStatus("Расчёт прогноза…", true);
                var serializer = new JavaScriptSerializer();
                string json = serializer.Serialize(new
                {
                    country_code = country.Code,
                    origin = (int)yearBox.Value,
                    horizon = (int)horizonBox.Value
                });
                using (var content = new StringContent(json, Encoding.UTF8, "application/json"))
                using (var response = await http.PostAsync("predict", content, lifetime.Token))
                {
                    string body = await response.Content.ReadAsStringAsync();
                    if (!response.IsSuccessStatusCode)
                        throw new InvalidOperationException("HTTP " + (int)response.StatusCode + ": " + body);
                    var result = serializer.Deserialize<ForecastResponse>(body);
                    if (result == null || result.forecast == null)
                        throw new InvalidDataException("Некорректный ответ сервера.");
                    forecastGrid.Rows.Clear();
                    foreach (var row in result.forecast)
                        forecastGrid.Rows.Add(row.year, row.population.ToString("N0"));
                    resultLabel.Text = "Результат прогноза — " + result.country;
                    SetStatus("Прогноз построен от " + result.origin + " года", true);
                }
            }
            catch (OperationCanceledException) { SetStatus("Запрос отменён или превышено время ожидания", false); }
            catch (Exception ex)
            {
                SetStatus("Ошибка запроса: " + ex.Message, false);
                ready = false;
            }
            finally { if (!IsDisposed && !Disposing) predictButton.Enabled = ready && SelectedCountry != null; }
        }

        private void Form1_FormClosing(object sender, FormClosingEventArgs e)
        {
            lifetime.Cancel();
            if (ownedServer != null)
            {
                try { if (!ownedServer.HasExited) ownedServer.Kill(); }
                catch (InvalidOperationException) { }
                catch (System.ComponentModel.Win32Exception) { }
                ownedServer.Dispose();
            }
            http.Dispose();
            // Pending async handlers may still observe the cancellation token.
        }
    }

    public sealed class HealthResponse { public string status { get; set; } public int rows { get; set; } }
    public sealed class ForecastResponse
    {
        public string country { get; set; }
        public int origin { get; set; }
        public ForecastRow[] forecast { get; set; }
    }
    public sealed class ForecastRow { public int year { get; set; } public long population { get; set; } }
}
