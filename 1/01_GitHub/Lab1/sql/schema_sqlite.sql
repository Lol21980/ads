PRAGMA foreign_keys=ON;
CREATE TABLE datasets(dataset_id INTEGER PRIMARY KEY,dataset_name TEXT NOT NULL UNIQUE);
CREATE TABLE countries(country_code TEXT PRIMARY KEY,country_name TEXT NOT NULL,region TEXT,income_group TEXT);
CREATE TABLE indicators(indicator_code TEXT PRIMARY KEY,indicator_name TEXT NOT NULL,indicator_topic TEXT,indicator_definition TEXT);
CREATE TABLE observations(observation_id INTEGER PRIMARY KEY,dataset_id INTEGER NOT NULL,country_code TEXT NOT NULL,indicator_code TEXT NOT NULL,year INTEGER NOT NULL CHECK(year BETWEEN 1960 AND 2100),value REAL,footnote TEXT,UNIQUE(dataset_id,country_code,indicator_code,year),FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id),FOREIGN KEY(country_code) REFERENCES countries(country_code),FOREIGN KEY(indicator_code) REFERENCES indicators(indicator_code));
CREATE INDEX idx_observations_year ON observations(year);
CREATE INDEX idx_observations_country_indicator_year ON observations(country_code,indicator_code,year);

