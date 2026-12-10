// Optional second pinger for reelmaker's scheduler (docs/17-scheduler.md), in Google Apps Script.
// Starts .github/workflows/clock.yml every 5 minutes, like the cron-job.org job, so either one alone keeps
// slots on time. Extra pings are harmless (reelmaker.clock only dispatches slots that have no run yet).
// Setup: script.google.com > New project > paste this file > Project settings > Script properties: add
// GH_TOKEN = the fine-grained token (Actions: read and write, this repo only) > run setup() once and allow.
const URL = 'https://api.github.com/repos/ANANT0419/reelmaker/actions/workflows/clock.yml/dispatches';

function ping() {
  const token = PropertiesService.getScriptProperties().getProperty('GH_TOKEN');
  const r = UrlFetchApp.fetch(URL, {
    method: 'post', contentType: 'application/json', payload: JSON.stringify({ref: 'main'}),
    headers: {Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json'},
    muteHttpExceptions: true,
  });
  if (r.getResponseCode() !== 204) throw new Error('GitHub said ' + r.getResponseCode() + ': ' + r.getContentText());
}

function setup() {  // run once: replaces any old trigger with one every 5 minutes, then pings to test
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('ping').timeBased().everyMinutes(5).create();
  ping();
}
