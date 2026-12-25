namespace PopulationAnalytics.WinForms
{
    partial class Form1
    {
        private System.ComponentModel.IContainer components = null;
        private System.Windows.Forms.Label titleLabel;
        private System.Windows.Forms.Label subtitleLabel;
        private System.Windows.Forms.Label countryLabel;
        private System.Windows.Forms.Label yearLabel;
        private System.Windows.Forms.Label regionLabel;
        private System.Windows.Forms.Label horizonLabel;
        private System.Windows.Forms.ComboBox countryBox;
        private System.Windows.Forms.NumericUpDown yearBox;
        private System.Windows.Forms.NumericUpDown horizonBox;
        private System.Windows.Forms.TextBox regionBox;
        private System.Windows.Forms.CheckBox historicalBox;
        private System.Windows.Forms.Button predictButton;
        private System.Windows.Forms.Button reconnectButton;
        private System.Windows.Forms.DataGridView forecastGrid;
        private System.Windows.Forms.DataGridViewTextBoxColumn yearColumn;
        private System.Windows.Forms.DataGridViewTextBoxColumn populationColumn;
        private System.Windows.Forms.Label resultLabel;
        private System.Windows.Forms.Label statusLabel;

        protected override void Dispose(bool disposing)
        {
            if (disposing && components != null) components.Dispose();
            base.Dispose(disposing);
        }

        private void InitializeComponent()
        {
            this.components = new System.ComponentModel.Container();
            this.titleLabel = new System.Windows.Forms.Label();
            this.subtitleLabel = new System.Windows.Forms.Label();
            this.countryLabel = new System.Windows.Forms.Label();
            this.yearLabel = new System.Windows.Forms.Label();
            this.regionLabel = new System.Windows.Forms.Label();
            this.horizonLabel = new System.Windows.Forms.Label();
            this.countryBox = new System.Windows.Forms.ComboBox();
            this.yearBox = new System.Windows.Forms.NumericUpDown();
            this.horizonBox = new System.Windows.Forms.NumericUpDown();
            this.regionBox = new System.Windows.Forms.TextBox();
            this.historicalBox = new System.Windows.Forms.CheckBox();
            this.predictButton = new System.Windows.Forms.Button();
            this.reconnectButton = new System.Windows.Forms.Button();
            this.forecastGrid = new System.Windows.Forms.DataGridView();
            this.yearColumn = new System.Windows.Forms.DataGridViewTextBoxColumn();
            this.populationColumn = new System.Windows.Forms.DataGridViewTextBoxColumn();
            this.resultLabel = new System.Windows.Forms.Label();
            this.statusLabel = new System.Windows.Forms.Label();
            ((System.ComponentModel.ISupportInitialize)(this.yearBox)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.horizonBox)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.forecastGrid)).BeginInit();
            this.SuspendLayout();
            // titleLabel
            this.titleLabel.AutoSize = true;
            this.titleLabel.Font = new System.Drawing.Font("Segoe UI", 20F, System.Drawing.FontStyle.Bold);
            this.titleLabel.Location = new System.Drawing.Point(24, 18);
            this.titleLabel.Name = "titleLabel";
            this.titleLabel.Text = "Прогноз населения";
            // subtitleLabel
            this.subtitleLabel.AutoSize = true;
            this.subtitleLabel.ForeColor = System.Drawing.Color.DimGray;
            this.subtitleLabel.Location = new System.Drawing.Point(28, 64);
            this.subtitleLabel.Name = "subtitleLabel";
            this.subtitleLabel.Text = "World Bank  •  Пятилетний логарифмический темп";
            // countryLabel
            this.countryLabel.AutoSize = true;
            this.countryLabel.Location = new System.Drawing.Point(28, 104);
            this.countryLabel.Name = "countryLabel";
            this.countryLabel.Text = "Страна";
            // countryBox
            this.countryBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.countryBox.FormattingEnabled = true;
            this.countryBox.Location = new System.Drawing.Point(28, 129);
            this.countryBox.Name = "countryBox";
            this.countryBox.Size = new System.Drawing.Size(382, 25);
            this.countryBox.TabIndex = 0;
            this.countryBox.SelectedIndexChanged += new System.EventHandler(this.CountryBox_SelectedIndexChanged);
            // yearLabel
            this.yearLabel.AutoSize = true;
            this.yearLabel.Location = new System.Drawing.Point(28, 174);
            this.yearLabel.Name = "yearLabel";
            this.yearLabel.Text = "Последний известный год";
            // yearBox
            this.yearBox.Location = new System.Drawing.Point(28, 198);
            this.yearBox.Name = "yearBox";
            this.yearBox.Size = new System.Drawing.Size(150, 25);
            this.yearBox.Enabled = false;
            this.yearBox.Minimum = new decimal(new int[] { 1965, 0, 0, 0 });
            this.yearBox.Maximum = new decimal(new int[] { 2024, 0, 0, 0 });
            this.yearBox.Value = new decimal(new int[] { 2024, 0, 0, 0 });
            this.yearBox.TabIndex = 2;
            // historicalBox
            this.historicalBox.AutoSize = true;
            this.historicalBox.Location = new System.Drawing.Point(195, 199);
            this.historicalBox.Name = "historicalBox";
            this.historicalBox.Text = "Выбрать другой год";
            this.historicalBox.TabIndex = 1;
            this.historicalBox.UseVisualStyleBackColor = true;
            this.historicalBox.CheckedChanged += new System.EventHandler(this.HistoricalBox_CheckedChanged);
            // regionLabel
            this.regionLabel.AutoSize = true;
            this.regionLabel.Location = new System.Drawing.Point(440, 104);
            this.regionLabel.Name = "regionLabel";
            this.regionLabel.Text = "Регион";
            // regionBox
            this.regionBox.Location = new System.Drawing.Point(440, 129);
            this.regionBox.Name = "regionBox";
            this.regionBox.ReadOnly = true;
            this.regionBox.Size = new System.Drawing.Size(330, 25);
            this.regionBox.TabStop = false;
            // horizonLabel
            this.horizonLabel.AutoSize = true;
            this.horizonLabel.Location = new System.Drawing.Point(440, 174);
            this.horizonLabel.Name = "horizonLabel";
            this.horizonLabel.Text = "Горизонт, лет";
            // horizonBox
            this.horizonBox.Location = new System.Drawing.Point(440, 198);
            this.horizonBox.Name = "horizonBox";
            this.horizonBox.Size = new System.Drawing.Size(110, 25);
            this.horizonBox.Minimum = new decimal(new int[] { 1, 0, 0, 0 });
            this.horizonBox.Maximum = new decimal(new int[] { 10, 0, 0, 0 });
            this.horizonBox.Value = new decimal(new int[] { 5, 0, 0, 0 });
            this.horizonBox.TabIndex = 3;
            // predictButton
            this.predictButton.Location = new System.Drawing.Point(28, 244);
            this.predictButton.Name = "predictButton";
            this.predictButton.Size = new System.Drawing.Size(174, 36);
            this.predictButton.Text = "Построить прогноз";
            this.predictButton.UseVisualStyleBackColor = true;
            this.predictButton.Enabled = false;
            this.predictButton.TabIndex = 4;
            this.predictButton.Click += new System.EventHandler(this.PredictButton_Click);
            // reconnectButton
            this.reconnectButton.Location = new System.Drawing.Point(214, 244);
            this.reconnectButton.Name = "reconnectButton";
            this.reconnectButton.Size = new System.Drawing.Size(168, 36);
            this.reconnectButton.Text = "Проверить сервер";
            this.reconnectButton.UseVisualStyleBackColor = true;
            this.reconnectButton.TabIndex = 5;
            this.reconnectButton.Click += new System.EventHandler(this.ReconnectButton_Click);
            // resultLabel
            this.resultLabel.AutoSize = true;
            this.resultLabel.Font = new System.Drawing.Font("Segoe UI", 11F, System.Drawing.FontStyle.Bold);
            this.resultLabel.Location = new System.Drawing.Point(28, 298);
            this.resultLabel.Name = "resultLabel";
            this.resultLabel.Text = "Результат прогноза";
            // forecastGrid
            this.forecastGrid.AllowUserToAddRows = false;
            this.forecastGrid.AllowUserToDeleteRows = false;
            this.forecastGrid.ReadOnly = true;
            this.forecastGrid.AutoSizeColumnsMode = System.Windows.Forms.DataGridViewAutoSizeColumnsMode.Fill;
            this.forecastGrid.ColumnHeadersHeightSizeMode = System.Windows.Forms.DataGridViewColumnHeadersHeightSizeMode.AutoSize;
            this.forecastGrid.Location = new System.Drawing.Point(28, 328);
            this.forecastGrid.Name = "forecastGrid";
            this.forecastGrid.Size = new System.Drawing.Size(742, 206);
            this.forecastGrid.Anchor = System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left | System.Windows.Forms.AnchorStyles.Right;
            this.forecastGrid.RowHeadersVisible = false;
            this.forecastGrid.SelectionMode = System.Windows.Forms.DataGridViewSelectionMode.FullRowSelect;
            this.yearColumn.Name = "yearColumn";
            this.yearColumn.HeaderText = "Год";
            this.yearColumn.ReadOnly = true;
            this.populationColumn.Name = "populationColumn";
            this.populationColumn.HeaderText = "Население, человек";
            this.populationColumn.ReadOnly = true;
            this.forecastGrid.Columns.AddRange(new System.Windows.Forms.DataGridViewColumn[] {
                this.yearColumn, this.populationColumn });
            this.forecastGrid.TabIndex = 6;
            // statusLabel
            this.statusLabel.AutoSize = false;
            this.statusLabel.Location = new System.Drawing.Point(28, 542);
            this.statusLabel.Size = new System.Drawing.Size(742, 32);
            this.statusLabel.Name = "statusLabel";
            this.statusLabel.Text = "Ожидание запуска";
            this.statusLabel.Anchor = System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left | System.Windows.Forms.AnchorStyles.Right;
            // Form1
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 19F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(800, 582);
            this.MinimumSize = new System.Drawing.Size(820, 560);
            this.Font = new System.Drawing.Font("Segoe UI", 10F);
            this.Name = "Form1";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "Анализ населения";
            this.Controls.Add(this.titleLabel);
            this.Controls.Add(this.subtitleLabel);
            this.Controls.Add(this.countryLabel);
            this.Controls.Add(this.countryBox);
            this.Controls.Add(this.yearLabel);
            this.Controls.Add(this.yearBox);
            this.Controls.Add(this.historicalBox);
            this.Controls.Add(this.regionLabel);
            this.Controls.Add(this.regionBox);
            this.Controls.Add(this.horizonLabel);
            this.Controls.Add(this.horizonBox);
            this.Controls.Add(this.predictButton);
            this.Controls.Add(this.reconnectButton);
            this.Controls.Add(this.resultLabel);
            this.Controls.Add(this.forecastGrid);
            this.Controls.Add(this.statusLabel);
            this.Shown += new System.EventHandler(this.Form1_Shown);
            this.FormClosing += new System.Windows.Forms.FormClosingEventHandler(this.Form1_FormClosing);
            ((System.ComponentModel.ISupportInitialize)(this.yearBox)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.horizonBox)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.forecastGrid)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();
        }
    }
}
