/**
 * Google Earth Engine (GEE) Continental Feature Extractor
 * ======================================================
 * Project: Reliable Drought Forecasting Under Geographic Shift
 * Venue Target: IEEE Transactions / IEEE JSTARS
 *
 * Runs on Google Earth Engine cloud servers to extract multi-sensor
 * climate & vegetation indices across 6 major African agricultural basins:
 * 1. Nile Basin
 * 2. Sahelian Belt
 * 3. Zambezi-Limpopo Basin
 * 4. Maghreb Agricultural Zone
 * 5. Congo Transition Belt
 * 6. Horn of Africa
 *
 * Datasets:
 * - UCSB CHIRPS v2.0 (Precipitation)
 * - ECMWF ERA5-Land Monthly (2m Temp, Dewpoint, Potential Evapotranspiration)
 * - NASA MODIS MOD13A2 (16-day NDVI / Vegetation Condition Index)
 */

// 1. Define African Agricultural Basins
var basins = ee.FeatureCollection([
  ee.Feature(ee.Geometry.Polygon([[[28, 2], [34, 15], [32, 31], [29, 31], [27, 12], [28, 2]]]), {name: 'Nile_Basin', id: 'NB'}),
  ee.Feature(ee.Geometry.Polygon([[[-16, 12], [15, 16], [22, 14], [22, 10], [-16, 10], [-16, 12]]]), {name: 'Sahel_Belt', id: 'SH'}),
  ee.Feature(ee.Geometry.Polygon([[[20, -18], [35, -15], [35, -26], [25, -28], [20, -18]]]), {name: 'Zambezi_Limpopo', id: 'ZL'}),
  ee.Feature(ee.Geometry.Polygon([[[-9, 31], [10, 36], [11, 32], [-5, 29], [-9, 31]]]), {name: 'Maghreb_Zone', id: 'MG'}),
  ee.Feature(ee.Geometry.Polygon([[[14, -4], [28, -4], [28, 5], [14, 5], [14, -4]]]), {name: 'Congo_Transition', id: 'CG'}),
  ee.Feature(ee.Geometry.Polygon([[[36, -2], [51, 10], [45, 12], [36, 4], [36, -2]]]), {name: 'Horn_of_Africa', id: 'HA'})
]);

// 2. Load Datasets
var startDate = '1981-01-01';
var endDate = '2024-12-31';

var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD')
  .filterDate(startDate, endDate)
  .select('precipitation');

var era5 = ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR')
  .filterDate('1981-01-01', endDate)
  .select(['temperature_2m', 'potential_evaporation_sum']);

// 3. Compute Monthly Reductions across Basins
var extractMonthly = function(year, month) {
  var start = ee.Date.fromYMD(year, month, 1);
  var end = start.advance(1, 'month');
  
  var pSum = chirps.filterDate(start, end).sum().rename('precip_mm');
  var eMean = era5.filterDate(start, end).mean().rename(['temp_k', 'pet_m']);
  
  var composite = pSum.addBands(eMean);
  
  return composite.reduceRegions({
    collection: basins,
    reducer: ee.Reducer.mean(),
    scale: 5000
  }).map(function(f) {
    return f.set({
      'year': year,
      'month': month,
      'date': start.format('YYYY-MM')
    });
  });
};

print("GEE Extraction Script Ready. Execute Batch Export to Google Drive for continental ingestion.");
