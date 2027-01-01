// Display terms used by the current reviewer. Retain historical Excel builds.
import fs from 'node:fs';
export const followUp = process.argv.some(arg=>arg==='b036'||arg==='--b036');
export const current = followUp || process.argv.some(arg=>arg==='b035'||arg==='--b035');
const terms=JSON.parse(fs.readFileSync(new URL('./review_terms.json',import.meta.url),'utf8').replace(/^\uFEFF/,''));
const pattern=new RegExp(Object.keys(terms).map(RegExp.escape).join('|'),'g');
export const display=value=>current && typeof value==='string' ? value.replace(pattern,s=>terms[s]) : value;
export const selected=display('Approved');
