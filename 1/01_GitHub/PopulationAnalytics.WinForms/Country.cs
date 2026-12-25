using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Microsoft.VisualBasic.FileIO;

namespace PopulationAnalytics.WinForms
{
    internal sealed class Country
    {
        public string Code { get; set; }
        public string Name { get; set; }
        public string Region { get; set; }
        public int FirstYear { get; set; }
        public int LastYear { get; set; }
        public string Display { get { return Code + " — " + Name; } }

        public static List<Country> Load(string path)
        {
            var countries = new Dictionary<string, Country>(StringComparer.OrdinalIgnoreCase);
            using (var csv = new TextFieldParser(path, System.Text.Encoding.UTF8))
            {
                csv.TextFieldType = FieldType.Delimited;
                csv.SetDelimiters(",");
                csv.HasFieldsEnclosedInQuotes = true;
                var header = csv.ReadFields();
                if (header == null) throw new FormatException("CSV пуст.");
                int code = Array.IndexOf(header, "country_code");
                int name = Array.IndexOf(header, "country_name");
                int region = Array.IndexOf(header, "region");
                int year = Array.IndexOf(header, "year");
                if (code < 0 || name < 0 || region < 0 || year < 0)
                    throw new FormatException("В CSV отсутствуют обязательные столбцы.");
                while (!csv.EndOfData)
                {
                    var fields = csv.ReadFields();
                    int y;
                    if (fields == null || fields.Length <= Math.Max(Math.Max(code, name), Math.Max(region, year))
                        || !int.TryParse(fields[year], NumberStyles.Integer, CultureInfo.InvariantCulture, out y))
                        continue;
                    if (y > 2024) continue;
                    string key = fields[code].Trim().ToUpperInvariant();
                    Country item;
                    if (!countries.TryGetValue(key, out item))
                    {
                        item = new Country { Code = key, Name = fields[name], Region = fields[region],
                                             FirstYear = y, LastYear = y };
                        countries.Add(key, item);
                    }
                    if (y < item.FirstYear) item.FirstYear = y;
                    if (y >= item.LastYear)
                    {
                        item.LastYear = y;
                        item.Name = fields[name];
                        item.Region = fields[region];
                    }
                }
            }
            return countries.Values.Where(c => c.Code.Length == 3 && c.LastYear >= 1965
                && c.LastYear - c.FirstYear >= 5).OrderBy(c => c.Code).ToList();
        }
    }
}
