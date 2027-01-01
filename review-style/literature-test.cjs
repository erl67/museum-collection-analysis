// Fulfil only the public files for this one review, including versioned dependencies.
const path = require('node:path');
const root = path.resolve(__dirname,'..');
const routes = {
  'research/literature/':'birds',
  'research/herps/literature/':'herps_literature',
  'research/vp/literature/':'paleo'
};
function folder(dist, route) {
  return routes[route] && [routes[route],'all'].includes(process.env.REVIEW_PREVIEW) ?
    path.resolve(root,'.work/literature',routes[route],'dist',route) : path.join(dist,route);
}
function asset(request, url, dist, route) {
  if (!routes[route]) return;
  const target = new URL(request.request().url());
  const key = target.origin + target.pathname;
  if (!key.startsWith(url+'reader/')) return;
  const name = key.slice(url.length);
  if (!/^reader\/(?:review\.css|(?:load|app)\.js|[\w-]+\.json\.gz)$/.test(name)) return;
  return request.fulfill({path:path.join(folder(dist,route),name)});
}
async function settled(page) {
  await page.waitForFunction(()=>document.body.classList.contains('active') &&
    document.getElementById('reader-status')?.hidden !== false);
}
module.exports = {folder,asset,settled,routes};
