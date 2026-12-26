#!/usr/bin/env node
'use strict';
// Run after research/library/build.py and copying the site assets.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');

if (process.argv.length !== 3) {
  console.error('用法  node site/check.cjs _public');
  process.exit(2);
}

function main() {
  const root = fs.realpathSync(process.argv[2]);
  function local(file) {
    assert(file && !/^[\\/]|[\\\x00-\x1f]/.test(file) && !file.split('/').includes('..'), '无效的站内路径 ' + file);
    const full = fs.realpathSync(path.resolve(root, file));
    assert(full.startsWith(root + path.sep) && fs.statSync(full).isFile() && fs.statSync(full).size,
      '缺少有效的站内文件 ' + file);
    return full;
  }
  function https(value) {
    const url = new URL(value);
    assert(/^https:\/\//.test(value) && !url.username && !url.password && !/[\s\\]/.test(value),
      '外部链接应使用不含凭据的 HTTPS 地址');
  }
  const html = fs.readFileSync(local('index.html'), 'utf8').replace(/<!--[\s\S]*?-->/g, '');
  const assets = new Set();
  for (const attr of html.matchAll(/\s(src|href)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/ig)) {
    const value = attr[2] ?? attr[3] ?? attr[4];
    if (attr[1].toLowerCase() === 'href' && value.startsWith('#')) continue;
    if (/^[a-z][a-z0-9+.\-]*:/i.test(value)) {
      https(value);
      continue;
    }
    const full = local(decodeURIComponent(value.split(/[?#]/, 1)[0]));
    assert(!assets.has(full), '重复载入资源 ' + value);
    assets.add(full);
  }

  // The three public files contain only a single window.NAME = JSON assignment.
  // Parse them as data instead of evaluating contributed scripts in CI.
  global.window = global;
  for (const [file, key] of [['data.js', 'CATALOG'], ['topics.js', 'TOPICS'], ['paths.js', 'PATHS']]) {
    const full = local(file);
    assert(assets.has(full), '首页未载入 ' + file);
    const assignment = fs.readFileSync(full, 'utf8').match(/^\s*window\.(\w+)\s*=\s*([\s\S]+?)\s*;?\s*$/);
    assert(assignment && assignment[1] === key, file + ' 缺少 window.' + key + ' 数据');
    window[key] = JSON.parse(assignment[2]);
  }

  function index(rows, code, name, known) {
    assert(Array.isArray(rows) && rows.length, name + ' 不能为空');
    const ids = new Set();
    for (const row of rows) {
      const id = code(row);
      assert(typeof id === 'string' && /^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(id), name + ' 编号错误 ' + id);
      assert(!ids.has(id), name + ' 重复编号 ' + id);
      if (known) assert(known.has(id), name + ' 未知编号 ' + id);
      ids.add(id);
    }
    return ids;
  }

  const {records, items, sections, policies, links, readingIds} = window.CATALOG;
  const byId = row => row.id;
  const byKey = row => row.key;
  const ids = index(records, byId, '资料');
  const terms = index(items, byKey, '知识条目');
  const numbers = index(sections, byId, '节号');
  const {sources,issues} = window.CATALOG.news;
  const feeds = index(sources, byId, '资讯源');
  const issueIds = index(issues, byId, '刊期');
  const receipts = window.CATALOG.archive.docs;
  index(receipts, byKey, '文档编号');
  for (const row of receipts) {
    assert(ids.has(row.id) || issueIds.has(row.id), '未编目的存档 ' + row.id);
    assert(!('parts' in row || 'text' in row || 'blocks' in row), '公开索引混入正文');
    if (row.origin) https(row.origin);
  }
  for (const row of [...sources,...issues]) {
    https(row.url);
    if (row.related) https(row.related);
    assert(row.sections.every(n => numbers.has(n)), '无效资讯节号 ' + row.id);
  }
  for (const row of issues) {
    assert(feeds.has(row.source), '缺少资讯源 ' + row.id);
    if (row.record) assert(ids.has(row.record), '缺少联读资料 ' + row.id);
  }
  index(policies, byKey, '政策索引');
  index(policies, byId, '政策原件', ids);
  assert(terms.has('C60') && readingIds.includes('C60'), '缺少能力建设释义');
  assert.equal(readingIds.length, 83, '释义数量不符');
  assert.equal(new Set(readingIds).size, 83, '释义编号重复');
  local('reading/index.html');
  const strategyHTML = fs.readFileSync(local('reading/strategy/index.html'),'utf8');
  const strategyIndex = window.CATALOG.strategy;
  assert.equal(strategyIndex.edition, 'COSP-20261226-100');
  assert.equal(Object.keys(strategyIndex.pages).length, 100);
  assert.deepEqual([...strategyHTML.matchAll(/<article id="p(\d+)"/g)].map(m=>Number(m[1])),
                   Array.from({length:100},(_,i)=>i+1));
  assert.equal((strategyHTML.match(/<figure>/g)||[]).length,15);
  for(const m of strategyHTML.matchAll(/(?:href|src)="([^"]+)"/g)){
    const url=m[1];
    if(url.startsWith('https:')) https(url.replace(/&amp;/g,'&'));
    else if(url.startsWith('#')) assert(strategyHTML.includes('id="'+url.slice(1)+'"'),url);
    else if(!['../index.html','../../index.html','../../mark.svg'].includes(url))local('reading/strategy/'+url);
  }
  for (const id of readingIds) {
    assert(terms.has(id), '释义未在资料目录登记 ' + id);
    const proof = fs.readFileSync(local('reading/' + id + '.html'), 'utf8');
    assert(proof.includes('COSP-20261225-308') && proof.includes('../#/item/' + id), '缺页或条目链接错误 ' + id);
    assert([...proof.matchAll(/href="\.\.\/#\/record\/(L\d+)"/g)].filter(m => ids.has(m[1])).length >= 5, '参阅未对齐 ' + id);
  }
  for (let n=1; n<=16; n++) {
    const method = fs.readFileSync(local('reading/method-' + String(n).padStart(2, '0') + '.html'), 'utf8');
    assert(method.includes('基本原理与方法') && method.includes('introduction.html'), '方法页缺失 ' + n);
  }
  local('reading/apache.svg');
  const intro = fs.readFileSync(local('reading/introduction-247.html'), 'utf8');
  for (const label of ['谁能和谁合作？','谁向谁学习？','谁能发起下一次合作？','id="p19"','apache.svg','../#/record/L76'])
    assert(intro.includes(label), '导论缺少 ' + label);
  const edition = window.CATALOG.primer;
  assert.equal(edition.edition, 'COSP-20261225-308');
  assert.equal(edition.pages, 308);
  assert.equal(edition.parts.length, 5);
  assert.equal(edition.parts.flatMap(p=>p.chapters).length, 16);
  const newSections = edition.parts.flatMap(p=>p.chapters.flatMap(c=>c.sections));
  assert.equal(newSections.length, 49);
  assert.equal(new Set(newSections.map(s=>s.id)).size, 49);
  for (const row of newSections)
    assert(row.related.length && row.related.every(s=>numbers.has(s)), '取材索引缺失 '+row.id);
  const lead = fs.readFileSync(local('reading/introduction.html'),'utf8');
  const leaves = [...lead.matchAll(/<section class="leaf" id="p(\d+)">([\s\S]*?)<\/section>/g)];
  assert.deepEqual(leaves.map(m=>Number(m[1])), [17,18,19,20,21,22], '导论页码');
  assert(!lead.includes('<img '), '导论六节沿用文字版');
  assert(leaves[3][2].includes('继承一项开源成果，可以不以原有合作的延续为前提。'));
  const principle = leaves[4][2];
  for (const t of ['开源创新的基本规律','参与者原有能力相近的条件下','第一重放大','第二重放大',
                   '还不足以判明因果','map.html#p24','conclusion.html#p287','afterword2.html#p307'])
    assert(principle.includes(t), '导论第 21 页缺少 '+t);
  const closing = fs.readFileSync(local('reading/afterword2.html'),'utf8');
  for (const t of ['id="p304"','id="p305"','id="p308"','五种网络各能说明什么','从网络的位置，到作出选择的能力','奥斯特罗姆'])
    assert(closing.includes(t),'后记二缺少 '+t);
  assert.equal((closing.match(/<table>/g)||[]).length,2);
  const destinations = new Map();
  function checkPageUrl(file, url) {
    const [name, hash] = url.split('#');
    const dest = name || file;
    if (!destinations.has(dest)) {
      const text = fs.readFileSync(local('reading/'+dest),'utf8');
      destinations.set(dest,new Set([...text.matchAll(/ id="([^"]+)"/g)].map(m=>m[1])));
    }
    if (hash) assert(destinations.get(dest).has(hash), file+' 引用的锚点不存在 '+url);
  }
  const cases = JSON.parse(fs.readFileSync(local('cases/index.json'), 'utf8'));
  const casePage = fs.readFileSync(local('cases/index.html'), 'utf8');
  assert.equal(cases.routes.length, 8);
  assert.equal(cases.sections.length, 57);
  for (const r of cases.sections)
    assert(casePage.includes('id="s' + r.id.replace('.', '-') + '"'), '缺少案例页入口 ' + r.id);
  local('cases/sections.csv');
  const shelf = fs.readFileSync(local('reading/shelf.html'), 'utf8');
  assert.equal(new Set([...shelf.matchAll(/href="\.\.\/#\/record\/(L\d+)"/g)].map(m=>m[1])).size,18);
  assert.equal([...shelf.matchAll(/<details><summary>联读/g)].length, 18, '书架联读不完整');
  assert.equal([...shelf.matchAll(/<h2 id="group/g)].length, 4, '书架分组不完整');
  const readingIndex = fs.readFileSync(local('reading/index.html'),'utf8');
  for (const m of shelf.matchAll(/href="index.html#(ch\d+)"/g))
    assert(readingIndex.includes('id="'+m[1]+'"'), '书架回读章节不存在 '+m[1]);
  for (const file of fs.readdirSync(path.join(root, 'reading')).filter(name=>name.endsWith('.html'))) {
    const text = fs.readFileSync(local('reading/' + file), 'utf8');
    for (const ref of text.matchAll(/(?:href|src)="([^"]+)"/g)) {
      const url = ref[1];
      if (url.startsWith('https:')) https(url);
      else if (url.startsWith('../#/record/')) assert(ids.has(url.split('/').pop()), file+' 引用错误 '+url);
      else if (url.startsWith('../#/item/')) assert(terms.has(url.split('/').pop()), file+' 条目错误 '+url);
      else if (url.startsWith('../#/section/')) assert(numbers.has(url.split('/').pop()), file+' 取材位置错误 '+url);
      else if (/^(?:[a-z0-9.-]+\.html)?#/i.test(url)) checkPageUrl(file,url);
      else if (!['../mark.svg','../style.css','../#/library','../cases/index.html'].includes(url) && !url.startsWith('#'))
        local('reading/'+url.split('#')[0]);
    }
  }
  for (const row of records) https(row.url);
  const pairs = new Set();
  for (const link of links) {
    const pair = link.item + '/' + link.id;
    assert(ids.has(link.id) && terms.has(link.item) && numbers.has(link.section), '无效关联 ' + pair);
    assert(!pairs.has(pair), '重复关联 ' + pair);
    pairs.add(pair);
  }

  let count = 0;
  function references(rows, context) {
    count += index(rows, byId, context + ' 的资料', ids).size;
    for (const ref of rows) assert(ref.why?.trim(), context + ' 缺少选读理由 ' + ref.id);
  }
  for (const [name, rows] of [['专题', window.TOPICS], ['路线', window.PATHS]]) {
    index(rows, byId, name);
    for (const entry of rows) {
      const label = name + ' ' + entry.id;
      assert(entry.title?.trim(), label + ' 缺少标题');
      if ('url' in entry) https(entry.url);
      index(entry.items, x => x, label + ' 的条目', terms);
      index(entry.sections, x => x, label + ' 的节号', numbers);
      if (rows === window.PATHS) references(entry.refs, label);
      else {
        assert(Array.isArray(entry.parts) && entry.parts.length, label + ' 缺少分段');
        entry.parts.forEach((part, n) => references(part.refs, label + ' 第 ' + (n + 1) + ' 段'));
      }
    }
  }
  const stories=window.CATALOG.stories;
  const storyKeys=index(stories, byId, '数据故事');
  assert(storyKeys.size >= 100);
  for (const story of stories) {
    assert(numbers.has(story.section) && story.related.every(k => storyKeys.has(k)), story.id+' 联读失败');
    const md=fs.readFileSync(local('stories/'+story.id+'.md'), 'utf8');
    assert(md.includes(story.title) && md.includes(story.limit) && story.locators.every(k => md.includes(k)), '故事导出不完整');
    assert(story.sources.every(k=>['L614','L615','L616'].includes(k)), '故事来源越界');
  }
  for (const file of ['stories.css','stories.js']) assert(assets.has(local(file)), '缺少故事库静态文件');
  for (const file of ['stories.json','catalog.csv','sources.json','COSP-Data-Stories.zip']) local('stories/'+file);
  const ds = window.CATALOG.datasets;
  assert(!window.TOPICS.some(x=>x.id==='data'), '数据专题路径与导读冲突');
  assert.deepEqual(records.filter(x=>x.topic==='data').map(x=>x.id).sort(), ['L614','L615','L616']);
  assert.equal(ds.metrics.length, 55);
  assert.equal(ds.models.length, 889);
  assert.equal(ds.monthly.reduce((n,r)=>n+Object.keys(r.months).length,0),5263);
  ds.registry.files.filter(x=>x.url).forEach(x=>https(x.url));
  // Stamp the generated entry point only after all public files have passed validation.
  // Keep stable story permalinks while the catalogue, app and exports change together.
  if (root === path.resolve(__dirname, '../_public')) {
    const indexPath = local('index.html');
    assert.equal(indexPath, path.join(root, 'index.html'));
    const hash = createHash('sha256');
    for (const f of [...assets, local('stories/COSP-Data-Stories.zip')]) {
      hash.update(path.basename(f)).update('\0').update(fs.readFileSync(f));
    }
    const version = hash.digest('hex').slice(0, 16);
    const source = fs.readFileSync(indexPath,'utf8');
    const stamped = source.replace(/((?:src|href)="[a-z0-9_-]+\.(?:js|css))(?:\?v=[a-z0-9.]+)?"/gi,
      (_, asset) => asset+'?v='+version+'"');
    for (const name of ['data.js','app.js','stories.js','stories.css'])
      assert(stamped.includes('"'+name+'?v='+version+'"'), '版本标记缺失 '+name);
    if (source !== stamped) fs.writeFileSync(indexPath, stamped);
    console.log('站点文件版本 '+version);
  }
  console.log('站点校验通过 · ' + [assets.size+' 个本地资源', ids.size+' 条资料', storyKeys.size+' 则数据故事', terms.size+' 个知识条目',
    newSections.length+' 节正文', numbers.size+' 个取材索引', pairs.size+' 处关联', (window.TOPICS.length+1)+' 个专题',
    window.PATHS.length+' 条路线', count+' 处导读引用', feeds.size+' 个资讯源', issues.length+' 条资讯', receipts.length+' 份文档状态'].join(' · '));
}

try { main(); } catch (error) {
  console.error('站点校验失败', error.message);
  process.exitCode = 1;
}
