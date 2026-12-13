// The case studies, in display order. `slug` is the page under /work/.
export const work = [
  {
    slug: 'nursery-placement',
    title: 'Where tree nurseries should go',
    text: '264 nursery sites that put all 18,055 mapped farms within a 30-minute walk, with terrain counted.',
    meta: 'Python, GeoPandas, SRTM elevation',
    stat: ['264', 'sites cover 18,055 farms'],
  },
  {
    slug: 'polygon-qa',
    title: 'Checking farm boundaries',
    text: 'Checking rules and a Windows app that sort farm boundaries into confirm, review and fix lists before a carbon audit sees them.',
    meta: 'Python, Shapely, desktop app',
    stat: ['3', 'lists: confirm, review, fix'],
  },
  {
    slug: 'territory-intake',
    title: 'Territory Intake: reviewing territory maps from partners',
    text: 'A desktop prototype that checks community territory maps sent by partner organisations, measures what they overlap and decides what may be shared. Built and tested on synthetic data.',
    meta: 'Python, GeoPandas, pyproj, desktop app',
    stat: ['10 of 18', 'records cleared to share'],
  },
  {
    slug: 'program-kpi',
    title: 'A farming program dashboard',
    text: 'One Power BI model, read straight from the program database in Salesforce, that took over from two spreadsheets updated by hand: 32 tables, 345 measures.',
    meta: 'Power BI, Power Query, DAX (Power BI formulas)',
    stat: ['345', 'measures, 32 tables'],
  },
  {
    slug: 'nursery-stock',
    title: 'Tree nursery stock counts',
    text: 'A weekly nursery log turned into a dashboard that shows which counts are fresh, which were copied forward and which are missing.',
    meta: 'Power BI, Power Query, Python',
    stat: ['58', 'measures across 9 pages'],
  },
  {
    slug: 'retail-analytics',
    title: 'A retail sales dashboard',
    text: 'Six report pages on a public sales dataset. Every number is defined once, as a named measure.',
    meta: 'Power BI',
    stat: ['22', 'named measures, 6 pages'],
  },
  {
    slug: 'polygon-lifecycle',
    title: 'A history for every farm boundary',
    text: 'One SOP (standard operating procedure) from field mapping to replacement, and a sign-off loop for 829 boundaries that needed redoing.',
    meta: 'SOP, ArcGIS Pro, TaroWorks',
    stat: ['829', 'boundaries sent back to the field'],
  },
  {
    slug: 'nest-coverage',
    title: 'Field visits in two countries',
    text: 'Kenya logged 7.2% coverage and Uganda 48.2% over similar windows. The analysis traced the gap to collection and reporting habits.',
    meta: 'Analysis, Kenya and Uganda',
    stat: ['7.2% / 48.2%', 'Kenya against Uganda'],
  },
];

// Shorter entries for the work index. No page of their own yet.
export const more = [
  {
    title: 'VM0047 deforestation compliance pipeline',
    where: 'Kenya and Uganda',
    text: 'A Python and Google Earth Engine pipeline that runs a ten-year retrospective deforestation check on farm boundaries and writes the Verra VM0047 carbon standard compliance report. It is in production use for the Uganda and Kenya projects.',
  },
  {
    title: 'TaroWorks to GIS converter',
    where: 'Kenya and Uganda',
    text: 'Field staff capture farm boundaries in TaroWorks, which exports them as GeoJSON text inside a CSV. This tool turns that export into GeoJSON, Shapefile and KML files ready for office review and for sending back to the field.',
  },
  {
    title: 'Boundary distance calculator',
    where: 'Kenya and Uganda',
    text: 'A Jupyter notebook using GeoPandas and Shapely. It loads the farm boundaries, matches each monitoring point to its farm by ID, measures the distance to the boundary and exports the results to Excel, so the check no longer needs someone to inspect each point in GIS.',
  },
  {
    title: 'Land cover change detection',
    where: 'Kenya and Uganda',
    text: 'Change detection with Sentinel-2, Landsat and Google Earth Engine: vegetation health maps (NDVI), deforestation alerts and land cover classes. The 2024 land cover maps reached 85 percent classification accuracy, checked against Kenya Forest Service ground-truth data.',
  },
  {
    title: 'Three role-specific Power BI dashboards',
    where: 'Kenya and Uganda',
    text: 'Dashboards for targeting, audit readiness and program coverage, used by more than 100 people a month. Live dashboards and reports built automatically from the figures cut reporting time sharply.',
  },
  {
    title: 'Inactive and deceased farmer workflow',
    where: 'Kenya and Uganda',
    text: 'A written procedure for the most sensitive status changes in the farmer registry: what is recorded in TaroWorks, which field visit is required, how a successor is handled and when the farm polygon has to be retaken.',
  },
  {
    title: 'Nursery data standard',
    where: 'Kenya and Uganda',
    text: 'Rules for recording community tree nursery data: seed quantities in place of "bags", batches separated by date, defined nursery stages, survival-rate tracking and a reconciliation check from seeds received to live plants.',
  },
  {
    title: 'Drone mapping of informal settlements',
    where: 'Kenya',
    text: 'Planned and flew drone missions over informal settlements for the Kenya Informal Settlements Improvement Project, then processed the imagery into stitched aerial maps (orthomosaics) and 3D models in Pix4D and Agisoft Metashape.',
  },
  {
    title: 'Farmer mapping for a national agriculture project',
    where: 'Kenya',
    text: 'Field data collection and spatial mapping for more than 20,000 farmers, feeding a national digital platform designed for one million.',
  },
  {
    title: 'Mosquito distribution and the physical environment',
    where: 'Technical University of Kenya, 2019',
    text: 'Final year project in Kisumu East. Landsat 8 land cover, land surface temperature and rainfall were compared with mosquito counts collected on the ground, and the output was a hotspot surface for targeting vector control.',
  },
];
