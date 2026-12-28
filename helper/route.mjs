// Storage is isolated by plugin ID. Dev, direct and market installs have separate IDs.
export function route(rows,version,dev){
  const allowed=dev ? ['onboard-coach-030@dev'] : ['onboard-coach@direct','chinasuai.onboard-coach@mira'];
  const matches=rows.filter(({plugin,key,kind,state})=>
    kind==='app' && state==='ready' && allowed.includes(plugin?.id) &&
    key===plugin.id+'/app/coach' && (dev || plugin.version===version));
  if(matches.length!==1) throw new Error('请确认仅启用一个与本助手版本一致的上手教练，或直接复制提示词。');
  return matches[0].plugin.id;
}
