/* Local semantic-release success plugin. No remote calls or shell execution. */
'use strict';
const fs = require('node:fs/promises');
const path = require('node:path');
exports.success = async function (opts, context) {
  if (context.options?.dryRun) return;
  if (!context.nextRelease || typeof context.nextRelease.version !== 'string' || !Array.isArray(context.releases) || !context.releases.length)
    throw new Error('OCS: a successful published release is required.');
  if (!Array.isArray(context.commits) || context.commits.length < 1 || context.commits.length > 250 ||
      context.commits.some(c => typeof c.message !== 'string' || Buffer.byteLength(c.message, 'utf8') > 65536))
    throw new Error('OCS: invalid or oversized commit list.');
  const messages = JSON.stringify(context.commits.map(c => c.message));
  if (Buffer.byteLength(messages, 'utf8') > 524288) throw new Error('OCS: commit list exceeds 512 KiB.');
  const requested = opts?.outputDir || 'ocs-release-input';
  if (typeof requested !== 'string' || !/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,80}$/.test(requested))
    throw new Error('OCS: use a simple new output directory name.');
  const dest = path.resolve(context.cwd, requested);
  await fs.mkdir(dest, {recursive:false,mode:0o700});
  try {
    await fs.writeFile(path.join(dest,'commits.json'),messages+'\n',{flag:'wx',mode:0o600});
    // Actual publication date is supplied by the release pipeline,
    // not inferred from a tag, a commit, or time of generation.
    await fs.writeFile(path.join(dest,'release.json'),JSON.stringify({published:true,version:context.nextRelease.version})+'\n',{flag:'wx',mode:0o600});
  } catch (e) {
    await fs.rm(dest,{recursive:true,force:true});throw e;
  }
  context.logger?.log('OCS release input prepared locally; supply actual publication date to the OCS adapter.');
};
