const { randomUUID } = require('node:crypto');
// Prepared integration for the existing Node.js Function App. Not deployed.
// Requires a supported Node.js runtime with fetch and AbortSignal.timeout.
const FEATURES = ['Application mode','Course','Daytime/evening attendance','Previous qualification','Application order','Previous qualification (grade)','Admission grade','Age at enrollment'];
const INTEGER_FIELDS = new Set([...FEATURES.slice(0,5), FEATURES[7]]);
module.exports = async function (context, req) {
  const reply = (status, body) => { context.res = {status, headers:{'Content-Type':'application/json'}, body}; };
  let body = req.body;
  if (typeof body === 'string') { try { body = JSON.parse(body); } catch { return reply(400,{error:'Expected valid JSON.'}); } }
  const rows = body && body.data;
  if (!Array.isArray(rows) || rows.length < 1 || rows.length > 100) return reply(400,{error:'Expected data containing 1 to 100 records.'});
  for (const row of rows) {
    if (!row || typeof row !== 'object' || Array.isArray(row)) return reply(400,{error:'Each record must be an object.'});
    for (const field of FEATURES) {
      if (typeof row[field] !== 'number' || !Number.isFinite(row[field]) || (INTEGER_FIELDS.has(field) && !Number.isInteger(row[field]))) return reply(400,{error:'Invalid enrollment fields.'});
    }
  }
  const uri = process.env.AML_SCORING_URI;
  const key = process.env.AML_ENDPOINT_KEY;
  if (!uri || !key) return reply(500,{error:'Prediction service is not configured.'});
  try {
    const correlationId = randomUUID();
    const response = await fetch(uri,{method:'POST',headers:{Authorization:'Bearer '+key,'Content-Type':'application/json','x-ms-client-request-id':correlationId},body:JSON.stringify({input_data:{columns:FEATURES,data:rows.map(row=>FEATURES.map(field=>row[field]))}}),signal:AbortSignal.timeout(30000)});
    context.log('AML scoring response', JSON.stringify({correlationId,status:response.status,amlRequestId:response.headers.get('x-ms-request-id')}));
    if (!response.ok) return reply(502,{error:'Prediction service unavailable.'});
    const predictions = await response.json();
    if (!Array.isArray(predictions) || predictions.length !== rows.length || predictions.some(p=>typeof p !== 'string')) return reply(502,{error:'Unexpected prediction response.'});
    return reply(200,predictions);
  } catch (error) {
    return reply(error.name === 'TimeoutError' ? 504 : 502,{error:'Prediction service unavailable.'});
  }
};
