-- P63 SAMPLE schema (SQLite). Clean readings only; defects quarantined.
CREATE TABLE sites (
  site_id TEXT PRIMARY KEY, site_name TEXT, city TEXT,
  site_type TEXT, area_sqm INTEGER);
CREATE TABLE site_departments (
  site_id TEXT, department TEXT, allocation_share REAL,
  PRIMARY KEY (site_id, department));
CREATE TABLE meters (
  meter_id TEXT PRIMARY KEY, site_id TEXT, utility TEXT);
CREATE TABLE readings (
  meter_id TEXT, site_id TEXT, utility TEXT, reading_date TEXT,
  peak_kwh REAL, offpeak_kwh REAL, volume_m3 REAL,
  max_demand_kw REAL, baseline_units REAL,
  PRIMARY KEY (meter_id, reading_date));
CREATE TABLE reading_costs (
  reading_key TEXT PRIMARY KEY, variable_cost_pkr REAL);
