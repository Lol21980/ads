DROP TABLE IF EXISTS observations,indicators,countries,datasets CASCADE;
CREATE TABLE datasets(dataset_id SMALLINT PRIMARY KEY,dataset_name TEXT NOT NULL UNIQUE);
CREATE TABLE countries(country_code VARCHAR(3) PRIMARY KEY,country_name TEXT NOT NULL,region TEXT,income_group TEXT);
CREATE TABLE indicators(indicator_code TEXT PRIMARY KEY,indicator_name TEXT NOT NULL,indicator_topic TEXT,indicator_definition TEXT);
CREATE TABLE observations(observation_id BIGSERIAL PRIMARY KEY,dataset_id SMALLINT NOT NULL REFERENCES datasets(dataset_id),country_code VARCHAR(3) NOT NULL REFERENCES countries(country_code),indicator_code TEXT NOT NULL REFERENCES indicators(indicator_code),year SMALLINT NOT NULL CHECK(year BETWEEN 1960 AND 2100),value DOUBLE PRECISION,footnote TEXT,UNIQUE(dataset_id,country_code,indicator_code,year));
CREATE INDEX idx_observations_year ON observations(year);
CREATE INDEX idx_observations_country_indicator_year ON observations(country_code,indicator_code,year);

