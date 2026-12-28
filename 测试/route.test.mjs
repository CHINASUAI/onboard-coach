import {test} from 'node:test';
import assert from 'node:assert/strict';
import {route} from '../helper/route.mjs';

function row(id,version='0.3.0',state='ready'){
  return {key:id+'/app/coach',kind:'app',state,plugin:{id,version}};
}
const local=row('onboard-coach@direct');
const market=row('chinasuai.onboard-coach@mira');
const dev=row('onboard-coach-030@dev','0.0.0-dev');
test('本地安装与旧市场版并存，只选同版就绪入口',()=>{
  assert.equal(route([row(market.plugin.id,'0.2.1'),local,dev],'0.3.0',false),local.plugin.id);
});
test('正常市场安装与显式开发模式',()=>{
  assert.equal(route([market,dev],'0.3.0',false),market.plugin.id);
  assert.equal(route([market,dev],'0.3.0',true),dev.plugin.id);
});
test('重名、缺失、未就绪时停止，不把请求发到错误的位置',()=>{
  for(const rows of [[local,market],[row('other@direct')],[row(market.plugin.id,'0.3.0','paused')],[dev],[]]){
    assert.throws(()=>route(rows,'0.3.0',false));
  }
});
