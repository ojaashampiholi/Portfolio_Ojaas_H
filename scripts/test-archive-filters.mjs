import assert from 'node:assert/strict';
import {matchesArchive,readArchiveFilters} from '../public/archive-filters.js';
const row={topics:['ai-evaluation','human-review'],source:'LinkedIn',format:'Short post',year:'2026',search:'Human review and LLM judgments'};
assert(matchesArchive(row,{topic:'ai-evaluation',source:'LinkedIn',format:'Short post',year:'2026',q:'human judgments'}));
for(const filter of [{topic:'ranking-systems'},{source:'Medium'},{format:'Essay'},{year:'2025'},{q:'nonexistent'}])assert(!matchesArchive(row,filter));
const allowed={topic:['','ai-evaluation'],source:['','LinkedIn'],format:['','Short post'],year:['','2026']};
assert.deepEqual(readArchiveFilters(new URLSearchParams('topic=bad&source=LinkedIn&format=Essay&year=2026&sort=oldest&q=judge'),allowed),{topic:'',source:'LinkedIn',format:'',year:'2026',sort:'oldest',q:'judge'});
assert(matchesArchive(row,{q:'HÚMAN'}));
console.log('PASS: combined facets, search normalization, invalid parameter handling.');
