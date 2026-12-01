import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const elements = new Map();
class FakeElement {
  constructor() {this.isConnected=false;this.shadowRoot={querySelector:()=>null,innerHTML:''};}
  attachShadow(){return this.shadowRoot;}
}
const source=fs.readFileSync(new URL('../custom_components/xibo_player/frontend/xibo-player-card.js',import.meta.url),'utf8');
vm.runInNewContext(source,{
  HTMLElement:FakeElement,
  customElements:{get:name=>elements.get(name),define:(name,cls)=>elements.set(name,cls)},
  window:{customCards:[]},
  console:{info:()=>{}},
  URL,location:{protocol:'https:'}
});
test('registers player and editor',()=>{
  assert.ok(elements.get('xibo-player-card'));
  assert.ok(elements.get('xibo-player-card-editor'));
});
test('rejects unsafe URLs',()=>{
  const card=new (elements.get('xibo-player-card'))();
  for (const url of ['javascript:alert(1)','data:text/html,test','https://user:pass@x/pwa/','https://x/pwa?key=x']) {
    assert.throws(()=>card.setConfig({player_url:url}));
  }
});
test('accepts safe player URL',()=>{
  const card=new (elements.get('xibo-player-card'))();
  assert.doesNotThrow(()=>card.setConfig({player_url:'https://cms.example.org/player/pwa/'}));
});
