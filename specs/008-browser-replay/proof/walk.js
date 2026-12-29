#!/usr/bin/env node
// T023. Browser observations only. No server, game, credentials or page-state injection.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {createHash} = require('node:crypto');
const root = path.resolve(__dirname, '..');
const dir = path.join(root, 'prototype');
const entry = pathToFileURL(path.join(dir, 'index.html')).href;
const pkg = require.resolve('playwright-core/package.json', {
  paths: [root, path.resolve(root, '../../outputs/academy-web-audit')]
});
const {chromium} = require(path.dirname(pkg));
const sha = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const fgSource = path.join(root,'contracts/cases.json');
const files = () => Object.fromEntries([...fs.readdirSync(dir, {recursive:true})
  .map(s => path.join(dir, s)).filter(f => fs.statSync(f).isFile()).sort(), __filename]
  .map(f => [path.relative(root, f), sha(f)]));
const out = fs.mkdtempSync('/private/tmp/aoe15-walk-');
const report = {
  start: new Date().toISOString(), before: files(), node: process.version,
  contractBefore:sha(fgSource), playwright: require(pkg).version, runs: [], errors: [], shots: {}
};
const save = () => fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 2));
const action = (a, v) => (a==='tab' ? '#inspector ' : '') + 'button[data-action="' + a + '"]' + (v ? '[data-value="' + v + '"]' : '');
const scene = a => '[data-scene="' + a + '"]';
const lens = id => '#scene [data-lens="' + id + '"]';
const unit = id => '[data-object="' + id + '"]';
const modes = ['immersive', 'pro', 'data', 'tactical', 'ai', 'teaching'];

// Expected event groups come directly from the independent FG-01 contract,
// never the page's own event list, labels, or projection.
const fgCases = JSON.parse(fs.readFileSync(fgSource,'utf8'));
const f05 = fgCases.checks.find(c=>c.id==='F05');
const fgLabels = {
  plan:/约定\s*26:00\s*交接/,split:/B\s*派三骑前往渡口/,spot:/侦察发现三骑/,
  receipt:/收到三骑动向/,ready:/四骑可动/,route:/路线条件/,block:/渡口近路阻断/,
  confirm:/收到阻断确认/,order:/回援\s*·\s*下令/,accept:/回援\s*·\s*受理/,
  start:/回援\s*·\s*实启/,pressure:/开始压门/,breach:/东门破口/,arrive:/四骑到场/,
  release:/阻断记录结束/,resign:/A\s*认输.*胜方未知/,end:/结算\s*·\s*B\s*胜/
};
const winner = /[AB]\s*(?:获胜|胜利|胜)|胜方\s*(?:是|为|[：:])?\s*[AB]/;
function fgExpected(seat) {
  const groups = new Map();
  for (const {id,at_ms,prefix,proof,audience} of fgCases.events) {
    if (!audience.includes(seat)) continue;
    const time = [Math.floor(at_ms/60000),at_ms/1000%60].map(n=>String(n).padStart(2,'0')).join(':');
    const key = time+'#'+prefix;
    if (!groups.has(key)) groups.set(key,{time,prefix,ids:[],sources:[],labels:[]});
    const group = groups.get(key);
    group.ids.push(id);
    group.sources.push(...proof.split(/\s*\+\s*/));
    group.labels.push(fgLabels[id]);
  }
  return [...groups.values()];
}

async function walk(browser, name, [width,height], input, scenario) {
  const touch = input === 'tap', keys = input === 'keys';
  const viewport = {width,height};
  const context = await browser.newContext({
    offline:true, serviceWorkers:'block', hasTouch:touch, viewport,
    reducedMotion:width < 760 ? 'reduce' : 'no-preference', locale:'zh-CN'
  });
  const run = {name, viewport, input, files:[], steps:[], cases:[]};
  report.runs.push(run);
  const page = await context.newPage();
  page.setDefaultTimeout(20000);
  const error = msg => report.errors.push(name + ' ' + msg);
  context.on('request', req => {
    const url = req.url();
    if (url.startsWith(pathToFileURL(dir + path.sep).href)) run.files.push(path.basename(url));
    else if (!/^(data|blob):/.test(url)) error('非样例请求 ' + url);
  });
  page.on('pageerror', err => error(err.stack || String(err)));
  page.on('console', msg => { if (msg.type() === 'error') error(msg.text()); });
  const one = css => page.locator(css).filter({visible:true});
  const shown = css => one(css).isVisible();
  const text = css => one(css).innerText();
  const attr = (css, key) => one(css).getAttribute('data-' + key);
  const focus = css => one(css).evaluate(e => e === document.activeElement);
  const k = page.keyboard, cdp = await context.newCDPSession(page);
  let current, attempted = '载入', travel = [];
  const start = id => {current = id; attempted = id;};
  const done = () => {run.cases.push(current);};
  async function shot(label, fullPage = true) {
    const file = name + '-' + label + '.png', dest = path.join(out,file);
    await page.screenshot({path:dest,fullPage,timeout:20000});
    report.shots[file] = sha(dest);
  }
  async function record(what) {
    // A focused native control can lose focus after layout when it becomes disabled.
    if (keys && [action('prev'),action('next'),scene('zoomIn'),scene('zoomOut')].includes(what)) {
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    }
    const s = await page.evaluate(() => {
      const active = document.activeElement;
      const read = id => document.getElementById(id)?.value;
      const r = active.getBoundingClientRect();
      const describe = e => e.id || e.dataset.action || e.dataset.scene || e.tagName;
      const bad = [...document.querySelectorAll('button,select,input,[role="tab"]')].filter(e => {
        const b = e.getBoundingClientRect();
        return b.width && b.height && (b.x < -1 || b.right > innerWidth + 1);
      }).map(describe);
      return {
        clock:document.querySelector('#clock')?.innerText, sample:read('sample'),
        live:document.querySelector('#live')?.textContent,
        observer:read('observer'), mode:read('mode'), focus:describe(active), disabled:!!active.disabled,
        focusText:(active.getAttribute('aria-label') || active.innerText || '').slice(0,55),
        focusBox:[r.x,r.y,r.width,r.height].map(Math.round),
        width:document.documentElement.scrollWidth, bad, text:document.body.innerText,
        lenses:[...document.querySelectorAll('#scene [data-lens]')].map(e=>({
          ...e.dataset, terrain:e.querySelectorAll('[data-x][data-y]').length,
          units:[...e.querySelectorAll('[data-object]')].map(o=>({...o.dataset})),
          notes:[...e.querySelectorAll('[data-note]')].map(o=>o.innerText)
        })),
        mini:[...document.querySelectorAll('#scene [data-mini]')].map(e=>e.dataset.mini)
      };
    });
    run.steps.push({case:current, what, travel, ...s});
    travel = [];
    assert.equal(s.width, width, what + ' 页面横向溢出');
    assert.deepEqual(s.bad, [], what + ' 控件越过左右边界');
    if (keys && run.steps.length > 1 && what!=='失败现场') {
      const [,y,,h] = s.focusBox;
      assert.ok(!s.disabled && s.focus!=='BODY' && h>0 && y>=-1 && y+h<=height+1,
        what+' 焦点丢失、停在禁用项或被裁切 '+s.focus);
    }
    return s;
  }
  async function to(css) {
    attempted = '键盘到 ' + css;
    const target = one(css);
    assert.equal(await target.count(), 1, attempted);
    for (let i=0; i<110; i++) {
      const state = await target.evaluate(e => {
        const a = document.activeElement;
        if (e === a) {
          const b = a.getBoundingClientRect(), x = b.x+b.width/2, y = b.y+b.height/2;
          return a.contains(document.elementFromPoint(x,y)) ? 'ok' : 'hidden';
        }
        if (e.getAttribute('role')==='tab' && a.getAttribute('role')==='tab')
          return (a.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_FOLLOWING) ? 'ArrowRight' : 'ArrowLeft';
        if (a.tabIndex >= 0 && (a.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_PRECEDING))
          return 'Shift+Tab';
        return 'Tab';
      });
      if (state === 'ok') return;
      assert.notEqual(state, 'hidden', '焦点被遮挡 ' + css);
      travel.push(state);
      await k.press(state);
    }
    assert.fail('Tab 不可达 ' + css);
  }
  async function activate(css) {
    attempted = css;
    if (keys) {await to(css); await k.press('Enter');}
    else if (touch) await one(css).tap();
    else await one(css).click();
    return record(css);
  }
  const click = (a,v) => activate(action(a,v));
  async function choose(id, value) {
    const css = '#' + id, select = one(css);
    attempted = css + '=' + value;
    if (keys) {
      await to(css);
      // Headless Chrome on macOS does not operate native popup menus with ArrowDown.
      // Type the first letter using keyboard events, including Chinese Unicode keys.
      const key = await select.evaluate((e,v) =>
        [...e.options].find(o=>o.value===v && !o.disabled)?.label[0],value);
      assert.ok(key,attempted);
      for (let i=0; i<2 && await select.inputValue()!==value; i++) {
        if (i) {
          // Let the native type-ahead prefix expire on the browser's clock.
          const wall = await page.evaluate(()=>performance.now());
          await page.waitForFunction(t=>performance.now()-t>=1400,wall);
        }
        assert.ok(await focus(css));
        travel.push(key);
        await cdp.send('Input.dispatchKeyEvent',{type:'keyDown', key, text:key, unmodifiedText:key});
        await cdp.send('Input.dispatchKeyEvent',{type:'keyUp', key});
      }
      await page.waitForFunction(([id,value])=>document.getElementById(id).value===value,[id,value]);
    } else await select.selectOption(value);
    assert.equal(await select.inputValue(), value);
    return record(css + '=' + value);
  }
  async function closeDialog(trigger) {
    if (keys) {await k.press('Escape'); await record('Esc');}
    else await activate('.dialog-head '+action('close'));
    assert.ok(!await shown('#dialog'));
    assert.ok(await focus(trigger), '弹层未还焦 ' + trigger);
  }
  async function panel(tab) {
    if (!await shown('#inspector')) await activate('.inspect-tools '+action('inspect'));
    if (tab) await click('tab', tab);
    return text('#panel');
  }
  async function hide() {
    if (width >= 760 || !await shown('#inspector')) return;
    if (keys) {await k.press('Escape'); await record('收起检视');}
    else await activate('#inspector '+action('inspect'));
    assert.ok(!await shown('#inspector'));
    if (keys) assert.ok(await focus('.inspect-tools '+action('inspect')), '检视未还焦');
  }
  async function seek(time) {
    await hide();
    await click('seek');
    if (keys) {await to('#timeInput'); await k.press('Meta+a'); await k.type(time);}
    else await one('#timeInput').fill(time);
    if (touch) await one('#locator button[type=submit]').tap();
    else await k.press('Enter');
    const s = await record('输入 ' + time + ' 并确认');
    assert.ok(!await shown('#dialog'), '定位未完成 ' + time);
    return s;
  }
  async function forbidden(pattern) {
    const aria = await page.locator('body').ariaSnapshot();
    run.steps.at(-1).aria = aria;
    const titles = await page.locator('body [title]').filter({visible:true})
      .evaluateAll(els=>els.map(el=>el.getAttribute('title')));
    run.steps.at(-1).titles = titles;
    assert.doesNotMatch([await page.locator('body').innerText(),aria,...titles].join('\n'),pattern);
    return aria;
  }
  async function lensAt(id) {
    if (!await shown(lens(id))) {
      await hide();
      await activate(scene(id === 'A' ? 'main' : 'second'));
    }
    assert.ok(await shown(lens(id)), '缺镜头 ' + id);
    return lens(id);
  }
  async function checkPoint(time, prefix, caption) {
    assert.equal(await text('#clock'),time);
    if (prefix===0) assert.match(await text('#phase'),/首组前/);
    if (prefix) assert.match(await text('#phase'), new RegExp('第 *'+prefix+' *组'));
    if (caption) assert.match(await text(width < 760 ? '#mobileCaption' : '#caption'),caption);
  }
  async function fromText(command) {
    await click('text');
    await activate('#dialogBody '+action(command));
    assert.ok(!await shown('#dialog'),'文字版停留在旧时刻');
    assert.ok(await focus(action('text')),'文字版未还焦');
  }
  async function hasGrid(count) {
    const grid = await one(lens('A')).locator('[data-x][data-y]').count();
    assert.equal(grid,count,'地形投影');
  }
  async function sg() {
    start('W01');
    await checkPoint('00:01.000',1,/踏水/);
    await hasGrid(96);
    assert.equal(await attr(unit('7#1'),'selected'),'true');
    await shot('01-opening');
    await click('source');
    assert.match(await text('#dialog'),/S1/);
    await closeDialog(action('source'));
    await choose('observer','U');
    await hasGrid(56);
    assert.equal(await attr(unit('7#1'),'selected'),'false');
    assert.equal(await page.locator('#scene [data-mini="7#1"]').count(),1);
    assert.equal(await page.locator('#scene [data-mini="9#1"]').count(),0);
    await forbidden(/9#1|烽台|转向北方|斥候停步/);
    await click('dual');
    await panel('objects');
    await click('select','7#1');
    await hide();
    await activate(scene('follow'));
    const A = lens('A'), B = lens('B');
    assert.equal(await attr(A,'follow'),'7#1');
    const pose = async l => Promise.all(['center','zoom','follow'].map(key => attr(l,key)));
    const mainBefore = await pose(A);
    await activate(scene('second'));
    await panel('objects');
    await click('select','2#1');
    await hide();
    const before = await attr(B,'zoom');
    await activate(scene('zoomIn'));
    assert.notEqual(await attr(B,'zoom'),before);
    if (keys) {
      for (const [control,levels,opposite] of [
        ['zoomIn',[2,3,4,6,8],'zoomOut'], ['zoomOut',[6,4,3,2,1.5,1],'zoomIn']
      ]) {
        for (const level of levels) {
          await activate(scene(control));
          assert.equal(await attr(B,'zoom'),String(level));
        }
        assert.ok(await one(scene(control)).isDisabled());
        assert.ok(await focus(scene(opposite)),'缩放到限后还焦');
      }
      await activate(scene('zoomIn'));
    }
    await activate(scene('main'));
    assert.deepEqual(await pose(A),mainBefore);
    assert.equal(await attr(A+' '+unit('2#1'),'selected'),'true');
    await shot('01-dual');
    done();

    start('W02');
    await seek('00:01.500');
    await checkPoint('00:01.500',1,/失去视野/);
    assert.equal(await attr(A,'center'),mainBefore[0]);
    assert.ok(!await attr(A,'follow'));
    for (const id of ['B','A']) {
      const side=await lensAt(id);
      assert.equal(await attr(side+' '+unit('2#1'),'selected'),'true');
      assert.equal(await page.locator('#scene '+unit('7#1')+', #scene [data-mini="7#1"]').count(),0);
    }
    const observed = await panel('objects');
    assert.match(observed,/末见/);
    assert.match(observed,/500\s*(毫秒|ms)|0\.5\s*秒/);
    assert.ok(!await shown(action('select','7#1')));
    const hidden = /9#1|烽台|斥候停步|斥候转向|转向 · |斥候北行|6[,，] *2\.5/;
    await forbidden(hidden);
    await shot('02-lost');
    await hide();
    await click('text');
    await forbidden(hidden);
    await closeDialog(action('text'));
    await choose('observer','V');
    await hasGrid(72);
    await forbidden(/工坊|工人|2#1|1#1|120\s*木/);
    await seek('1.75');
    await checkPoint('00:01.750',3,/转向/);
    const scout = A+' '+unit('7#1');
    assert.equal(await attr(scout,'heading'),'0');
    for (const prefix of [2,1]) {
      await click('prev');
      await checkPoint('00:01.750',prefix);
      assert.equal(await attr(scout,'heading'),'90');
    }
    await choose('observer','U');
    await forbidden(hidden);
    assert.match(await text('#phase'),/本刻无获准事件记录/);
    await forbidden(/本刻无事件|事件未发生/);
    await choose('observer','V');
    await checkPoint('00:01.750',1,/下令/);
    assert.equal(await attr(scout,'heading'),'90');
    await seek('2.5');
    await checkPoint('00:02.500',1,/停步/);
    await choose('observer','U');
    await forbidden(hidden);
    assert.equal(await page.locator('#scene '+unit('7#1')).count(),0);
    done();

    start('W03');
    await panel('objects');
    await click('select','2#1');
    await hide();
    await seek('2.1');
    await click('prev');
    await click('prev');
    for (const [ms,prefix,wood,queue] of [
      ['100',1,120,/空/], ['100',2,90,/等待/], ['100',3,90,/在产|生产中/],
      ['400',1,90,/50\s*%/], ['650',1,120,/空/]
    ]) {
      if (prefix!==1 || ms!=='100') await click('next');
      await checkPoint('00:02.'+ms,prefix);
      if (keys && ms==='650') assert.ok(await focus(action('prev')),'SG 末事件应转移到上一事件');
      assert.match(await text('#leftStats'),new RegExp(String(wood)));
      assert.match(await panel('objects'),queue);
      if (prefix===2) await shot('03-queue');
      await hide();
      if (ms==='100' && prefix<=2) {
        await choose('observer','V');
        await forbidden(/工坊|工人|2#1|1#1|队列|等待|实启/);
        await choose('observer','U');
        await checkPoint('00:02.100',prefix,prefix===1?/下令/:/受理/);
        assert.match(await text('#leftStats'),new RegExp(String(wood)));
        await panel('objects');
        await click('select','2#1');
        assert.match(await text('#panel'),queue);
        await hide();
      }
    }
    await choose('mode','data');
    await activate('#extras '+action('event','queue-accept'));
    await checkPoint('00:02.100',2);
    const data = await text('#extras');
    for (const value of [/90\s*木/,/队列.*等待/,/103\.5\s*木/,/550\s*毫秒/]) assert.match(data,value);
    await shot('03-stats');
    await choose('observer','V');
    assert.match(await text('#extras'),/木\s*55/);
    await forbidden(/103\.5|等待|工坊|工人|2#1|1#1/);
    await choose('observer','U');
    await choose('mode','pro');
    await seek('4.999');
    assert.match(await text('#phase'),/缺窗/);
    assert.equal(await page.locator('#scene [data-object],#scene [data-mini]').count(),0);
    assert.doesNotMatch(await text('#leftStats'),/120|90/);
    await seek('4');
    assert.match(await text('#phase'),/缺窗/);
    assert.equal(await page.locator('#scene [data-object],#scene [data-mini]').count(),0);
    assert.doesNotMatch(await text('#leftStats'),/120|90/);
    await shot('03-gap');
    await activate('#context '+action('recover'));
    await checkPoint('00:05.000');
    if (keys) assert.ok(await focus(action('seek')),'恢复后应聚焦定位');
    const fresh = A+' '+unit('7#2');
    assert.equal(await attr(fresh,'selected'),'false');
    assert.equal(await page.locator('#scene [data-mini="7#2"]').count(),1);
    assert.ok(!await attr(A,'follow'));
    await panel('objects');
    await click('select','7#2');
    await hide();
    assert.equal(await attr(fresh,'selected'),'true');
    await seek('6');
    await checkPoint('00:06.000');
    assert.ok(await one(action('next')).isDisabled());
    done();
  }
  async function fg() {
    const expected = {all:fgExpected('all'),U:fgExpected('U')};
    const groupFor = (seat,id) => expected[seat].find(g=>g.ids.includes(id));
    run.fgEvidence = [];
    async function auditGroup(seat, group, pathName, compareText = false, picture = '') {
      const {time,prefix,ids,sources,labels} = group;
      const result = {path:pathName,seat,mode:await one('#mode').inputValue(),time,prefix,ids,sources};
      run.fgEvidence.push(result);
      const stamp = prefix ? new RegExp('第\\s*'+prefix+'\\s*组') : /首组前/;
      const settled = ids.includes('end');
      const pastArrival = time>'26:22';
      const notIssued = time>='25:12' && (time<'25:40' || (time==='25:40' && !prefix));
      const uninterrupted = (time>'25:40' || time==='25:40' && prefix===3) && !pastArrival;
      const refsExpected = [...new Set([...sources,...(notIssued || uninterrupted ? ['E08'] : [])])].sort();
      assert.equal(await one('#observer').inputValue(),seat);
      await checkPoint(time,prefix);
      result.caption = await text(width<760?'#mobileCaption':'#caption');
      const live = page.locator('#live[role="status"][aria-live="polite"][aria-atomic="true"]');
      result.live = await live.textContent();
      result.liveTree = await live.ariaSnapshot();
      assert.ok(result.liveTree.includes(result.live),result.liveTree);
      assert.ok(result.live.includes(time));
      assert.match(result.live,stamp);
      for (const label of labels) {
        assert.match(result.caption,label);
        assert.match(result.live,label);
      }
      async function compare(scope) {
        const card = one(scope+' [data-evidence="current"]');
        assert.equal(await card.count(),1,scope+' 当前证据必须唯一');
        const evidence = {visible:await card.innerText(),aria:await card.ariaSnapshot()};
        result[scope] = evidence;
        const details = await card.locator('p').allInnerTexts();
        assert.match(details[0],stamp);
        if (ids.length===1) assert.ok(details[0].includes(sources[0]),details[0]);
        if (ids.length>1) {
          assert.match(details[0],/同组并列.*先后未知/);
          for (const [i,id] of ids.entries()) {
            const row = fgCases.events.find(e=>e.id===id);
            assert.ok(details[i+1].includes(row.proof),details[i+1]);
            assert.match(details[i+1],{receipt:/A\s*收报/,ready:/四骑可动/,route:/近路\s*36/}[id]);
          }
        }
        for (const value of Object.values(evidence)) {
          assert.ok(value.includes(time),value);
          assert.match(value,stamp);
          for (const label of labels) assert.match(value,label);
          const refs = [...new Set(value.match(/E\d\d(?:\.[a-z])?|layout\.G1/g) || [])].sort();
          assert.deepEqual(refs,refsExpected,value);
          if (notIssued) {
            assert.match(value,/回援尚未下令/);
            assert.match(value,/E08\s*·\s*m1.*25:12.*下令记录完整/);
          }
          if (uninterrupted) assert.match(value,/E08\s*·\s*m1.*无行军中断/);
          if (ids.includes('release')) assert.match(value,/此后通行待核/);
          if (ids.includes('resign')) assert.match(value,/胜方和局长均未知/);
          if (pastArrival) assert.doesNotMatch(value,/26:22|四骑到场|晚\s*(?:12|22)\s*秒/);
          if (!settled) assert.doesNotMatch(value,winner);
          if (settled) {
            assert.match(value,/1680\s*秒/);
            assert.match(value,/A\s*认输/);
          }
          if (time==='25:40') {
            assert.match(value,/m1/);
            if (!prefix) assert.doesNotMatch(value,/实际情况未知|已下令|受理|实启/);
            if (prefix) assert.ok(value.includes(['下令','受理','实启'].slice(0,prefix).join(' → ')),value);
            if (prefix===1) assert.doesNotMatch(value,/受理|实启/);
            if (prefix===2) assert.doesNotMatch(value,/实启/);
          }
        }
      }
      await panel('evidence');
      await compare('#panel');
      if (pastArrival) {
        result.history = await text('#panel [data-evidence="arrival"]');
        for (const item of [/26:22/,/E08/,/晚\s*22\s*秒/,/晚\s*12\s*秒/]) assert.match(result.history,item);
        assert.doesNotMatch(result.history,/E07|E11|认输|结算/);
      }
      if (!settled) await forbidden(winner);
      if (picture) await shot(picture);
      await hide();
      if (compareText) {
        await click('text');
        await compare('#dialogBody');
        if (!settled) await forbidden(winner);
        await closeDialog(action('text'));
      }
    }
    async function allGroups(seat) {
      await seek('24:48');
      if (await one('#observer').inputValue()!==seat) await choose('observer',seat);
      const groups = expected[seat];
      assert.equal(groups.length,seat==='all'?15:7);
      assert.equal(groups.flatMap(g=>g.ids).length,seat==='all'?17:9);
      for (const [index,group] of groups.entries()) {
        if (index) await click('next');
        await auditGroup(seat,group,'contract',true);
      }
      assert.ok(await one(action('next')).isDisabled());
    }
    async function f05Walk(seat) {
      if (await one('#observer').inputValue()!==seat) await choose('observer',seat);
      const window = fgCases.coverage.exhaustive.find(c=>c.query==='整队回援下令' && c.root==='m1');
      assert.deepEqual([window.from,window.through,window.proof],[[1512000,1],[1540000,3],'E08']);
      assert.deepEqual(f05.walk,[0,1,2,3,2,1,0]);
      const before = {time:'25:40',prefix:0,ids:[],sources:[window.proof],labels:[/回援尚未下令/]};
      await panel('events');
      await activate('#panel '+action('event','order'));
      await hide();
      for (const [i,prefix] of f05.walk.entries()) {
        if (!prefix) {
          await panel('events');
          await click('before');
          await hide();
        } else await click(prefix>f05.walk[i-1]?'next':'prev');
        const expectedGroup = prefix ? groupFor(seat,['order','accept','start'][prefix-1]) : before;
        assert.equal(expectedGroup.prefix,prefix);
        await auditGroup(seat,expectedGroup,'F05',true,i===0?'05-before-'+seat:'');
        assert.ok(run.fgEvidence.at(-1).caption.includes(f05.expect.stages[i]));
      }
    }
    start('W04');
    await choose('sample','FG');
    await checkPoint('26:22',1);
    await shot('04-arrival');
    await choose('observer','U');
    await seek('25:12');
    await checkPoint('25:12',1);
    assert.match(await panel('evidence'),/25:18/);
    await panel('layers');
    await click('route');
    await click('routeProof');
    assert.match(await text('#dialog'),/42/);
    assert.match(await text('#dialog'),/26:00/);
    await closeDialog(action('routeProof'));
    await hide();
    await seek('25:34');
    await checkPoint('25:34',null,/待核/);
    const history = await panel('evidence');
    assert.match(history,/25:12 记录.*四骑当时可动.*当前可动性未知/);
    await hide();
    await shot('04-unknown');
    await choose('observer','all');
    await checkPoint('25:34',1,/近路阻断/);
    await panel('events');
    await click('before');
    await hide();
    await checkPoint('25:34',0);
    await choose('observer','U');
    await checkPoint('25:34',null,/待核/);
    await choose('observer','all');
    await checkPoint('25:34',0);
    assert.doesNotMatch(await text(width<760?'#mobileCaption':'#caption'),/近路阻断/);
    await choose('observer','U');
    await seek('25:36');
    await checkPoint('25:36',1,/阻断确认/);
    const hidden = /东门破口|26:10|25:34|晚\s*12\s*秒|阻断记录结束/;
    await forbidden(hidden);
    await choose('observer','all');
    done();

    start('W05');
    await seek('24:48');
    assert.ok(await one(action('prev')).isDisabled());
    await click('next');
    await checkPoint('24:56',1);
    await click('prev');
    await checkPoint('24:48',1);
    if (keys) assert.ok(await focus(action('next')),'FG 首事件应转移到下一事件');
    if (input==='mouse') {
      await allGroups('all');
      await allGroups('U');
      await choose('observer','all');
    }
    await seek('26:30');
    await auditGroup('all',groupFor('all','release'),'release',true,'05-release');
    await seek('28:00');
    await checkPoint('28:00',2,/B 胜/);
    assert.ok(await one(action('next')).isDisabled());
    await fromText('before');
    await checkPoint('28:00',0);
    await forbidden(winner);
    await forbidden(/A\s*认输/);
    await click('next');
    await checkPoint('28:00',1,/认输.*胜方未知/);
    await forbidden(winner);
    await click('next');
    await checkPoint('28:00',2,/B 胜/);
    for (const mode of modes) {
      await choose('mode',mode);
      await click('prev');
      await auditGroup('all',groupFor('all','resign'),'result',true,mode==='pro'?'05-resign':'');
      await click('next');
      if (keys) assert.ok(await focus(action('prev')),'FG 末事件应转移到上一事件');
      await auditGroup('all',groupFor('all','end'),'result',true,mode==='pro'?'05-end':'');
    }
    await choose('mode','pro');
    await f05Walk('all');
    await f05Walk('U');
    await choose('observer','all');
    await checkPoint('25:40',0,/回援尚未下令/);
    await seek('25:40');
    await checkPoint('25:40',3,/实启/);
    await fromText('home');
    await checkPoint('26:22',1,/到场/);
    await seek('25:40');
    await checkPoint('25:40',3,/实启/);
    if (input==='mouse') {
      const rail = await one('#timeline .rail').boundingBox();
      const goal = await one('#timeline .mark[aria-label^="26:22"]').boundingBox();
      const y = goal.y + goal.height/2;
      const drag = async () => {
        await page.mouse.move(rail.x + rail.width*0.45,y);
        await page.mouse.down();
        await page.mouse.move(goal.x+goal.width/2,y,{steps:12});
        await record('拖到 26:22 候选');
        assert.equal(await text('#clock'),'25:40');
        assert.match(await text('#caption'),/候选.*26:22/);
      };
      await drag();
      await k.press('Escape');
      await page.mouse.up();
      await record('Esc 取消拖动');
      await checkPoint('25:40',3,/实启/);
      await drag();
      await page.mouse.up();
      await record('松开确认到场');
    } else await seek('26:22');
    await checkPoint('26:22',1,/到场/);
    await panel('objects');
    await click('select','reserve');
    await hide();
    done();

    start('W06');
    const cameras = async () => {
      for (const [id,place] of [['B','F'],['A','W']]) {
        const side = await lensAt(id);
        assert.equal(await attr(side,'center'),place);
      }
      assert.equal(await page.locator('[data-mini]').count(),0);
    };
    await cameras();
    assert.match(await text('#scene'),/选中.*回援编队/);
    const evidence = await panel('evidence');
    assert.match(evidence,/22\s*秒/);
    assert.match(evidence,/12\s*秒/);
    for (const [name,amount,anchor] of [['plan',22,/26:00/],['breach',12,/26:10/]]) {
      await click(name);
      assert.match(await text('#dialog'),anchor);
      assert.match(await text('#dialog'),new RegExp(amount+' *秒'));
      await shot('06-'+name);
      await closeDialog(action(name));
      await checkPoint('26:22',1);
      assert.equal(await text('#panel'),evidence);
      assert.match(await text('#scene'),/选中.*回援编队/);
    }
    await hide();
    await cameras();
    await choose('observer','U');
    const otherReference = /破口|26:10|25:34|阻断记录结束|(?:晚|[＋+])\s*12\s*秒|两[项种条]|第二[个项种条]|(?:另外|另一|其他|其余|第二个?)(?:的|[个项种条])?(?:参照|对照|依据|基准)|各自计算/;
    for (const mode of modes) {
      await choose('mode',mode);
      await checkPoint('26:22',1);
      await forbidden(otherReference);
      assert.match(await panel('evidence'),/22\s*秒/);
      await forbidden(otherReference);
      await click('plan');
      const details = await text('#dialog');
      assert.match(details,/26:00/);
      assert.match(details,/22\s*秒/);
      const tree = await forbidden(otherReference);
      assert.match(tree,/计划交接/);
      assert.match(tree,/22\s*秒/);
      if (mode==='pro') await shot('06-player');
      await closeDialog(action('plan'));
      await hide();
      await click('text');
      await forbidden(otherReference);
      await closeDialog(action('text'));
    }
    await choose('mode','pro');
    await click('source');
    await forbidden(otherReference);
    await closeDialog(action('source'));
    await choose('observer','all');
    await click('more');
    await click('remove');
    assert.match(await panel('evidence'),/22\s*秒/);
    await forbidden(/晚\s*12\s*秒|26:10/);
    await hide();
    await choose('observer','U');
    assert.match(await panel('evidence'),/22\s*秒/);
    await forbidden(/破口|撤下|撤证|26:10|晚\s*12\s*秒/);
    await hide();
    await choose('observer','all');
    assert.match(await panel('evidence'),/22\s*秒/);
    await forbidden(/晚\s*12\s*秒|26:10/);
    await hide();
    const missing = await seek('26:10');
    await checkPoint('26:10',null,/本刻无获准记录.*实际情况未知/);
    assert.match(await text('#phase'),/本刻无获准事件记录/);
    assert.match(missing.live,/26:10.*无获准.*未知/);
    const denial = /本刻无事件|未发生|没有发生|没有事件|本刻无新事件|回援尚未下令/;
    const tree = await forbidden(denial);
    assert.match(tree,/无获准/);
    assert.match(tree,/实际情况未知/);
    await panel('evidence');
    await forbidden(denial);
    const checkMissing = async scope => {
      const card = one(scope+' [data-evidence="current"]');
      for (const content of [await card.innerText(),await card.ariaSnapshot()]) {
        assert.match(content,/本刻无获准记录.*实际情况未知/);
        assert.match(content,/26:10.*本刻无获准事件记录/);
        assert.doesNotMatch(content,/E09|破口/);
      }
    };
    await checkMissing('#panel');
    assert.match(await text('#panel'),/压门开始.*持续情况未知/);
    await shot('06-no-record');
    await hide();
    await click('text');
    await forbidden(denial);
    await checkMissing('#dialogBody');
    await closeDialog(action('text'));
    await seek('26:22');
    await click('more');
    assert.match(await text('#dialog'),/恢复破口/);
    await click('remove');
    assert.match(await panel('evidence'),/12\s*秒/);
    await hide();
    done();

    start('W07');
    await panel('layers');
    await click('route');
    await hide();
    const notes = () => page.locator('#scene [data-note]').count();
    assert.ok(await notes() > 0);
    await shot('07-route');
    await panel('layers');
    await click('conflict');
    assert.match(await text('#context'),/冲突/);
    assert.ok(await notes() > 0);
    await click('fault');
    assert.match(await text('#context'),/故障/);
    assert.equal(await notes(),0);
    await checkPoint('26:22',1);
    await click('route');
    assert.ok(await notes() > 0);
    await click('route');
    assert.equal(await notes(),0);
    assert.ok(await page.locator('#scene [data-node]').count() > 0);
    await hide();
    await click('prev');
    await checkPoint('26:10',1,/破口/);
    await click('next');
    await checkPoint('26:22',1);
    await click('more');
    await click('deny');
    assert.match(await text('#context'),/不可用/);
    await checkPoint('26:22',1);
    await panel('objects');
    await click('select','reserve');
    await hide();
    for (const value of modes) {
      const result = await choose('mode',value);
      assert.match(await text('#scene'),/选中.*回援编队/);
      assert.equal(result.observer,'all');
      assert.equal(result.mode,value);
      await checkPoint('26:22',1);
      assert.equal(await page.locator('body').getAttribute('data-mode'),value);
    }
    done();

    start('W08');
    if (!await shown(action('question'))) await panel();
    await click('question');
    await checkPoint('25:12',1);
    const future = /25:(34|36|40|50)|26:(10|22|30)|28:00|破口|受理|实启|到场|压门|晚\s*(12|22)\s*秒|认输|B 胜|法兰克|不列颠/;
    await forbidden(future);
    await click('source');
    await forbidden(future);
    await closeDialog(action('source'));
    if (!await shown(action('hint'))) await panel();
    await click('hint');
    assert.match(await text('#extras'),/25:18/);
    await forbidden(future);
    if (await shown('#dialog')) await closeDialog(action('hint'));
    await click('reveal');
    assert.match(await text('#context'),/不可用/);
    await forbidden(future);
    await shot('08-question');
    await hide();
    for (const value of modes) {
      const result = await choose('mode',value);
      assert.equal(result.observer,'U');
      await checkPoint('25:12',1);
      await forbidden(future);
    }
    await click('text');
    await forbidden(future);
    await closeDialog(action('text'));
    await click('more');
    await forbidden(future);
    await click('disconnect');
    assert.ok(await shown('#blocked'));
    const old = /25:12|26:22|SG-02|FG-01|斥候|四骑|回援|工坊|路线|交接/;
    await forbidden(old);
    assert.ok(await focus('#blocked'));
    await click('late');
    assert.match(await text('#blocked'),/旧响应已丢弃/);
    await forbidden(old);
    assert.equal(await page.locator('#scene [data-lens]').count(),0);
    await shot('08-blocked');
    await click('reopen');
    assert.ok(!await shown('#blocked'));
    await checkPoint('25:12',1);
    await forbidden(future);
    done();
  }
  async function media() {
    start('W10');
    let cues = 0;
    await cdp.send('WebAudio.enable');
    cdp.on('WebAudio.audioNodeCreated', ({node}) => {
      if (/BufferSource/.test(node.nodeType)) cues++;
    });
    run.audio = [];
    run.realAudio = [];
    const seats = [['all',4],['U',2],['V',3]];
    const sounds = [
      ['step',1000,110,'7#1',['all','U','V']], ['built',1450,90,'2#1',['all','U']],
      ['turn',1750,75,'7#1',['all','V']], ['stop',2500,65,'7#1',['all','V']]
    ];
    async function settleSound() {
      // Give asynchronous WebAudio events a chance to arrive, even for zero.
      await page.waitForTimeout(300);
      await cdp.send('Runtime.getIsolateId');
    }
    await click('dual');
    await seek('0');
    await click('play');
    await page.waitForTimeout(300);
    await click('play');
    const frozen = (await record('手动暂停')).clock;
    const sceneHTML = await one('#scene').innerHTML();
    assert.notEqual(frozen,'00:00.000');
    await page.waitForTimeout(240);
    assert.equal((await record('暂停复核')).clock,frozen);
    assert.equal(await one('#scene').innerHTML(),sceneHTML);
    assert.equal(cues,0);
    await choose('speed','2');
    for (const [seat] of seats) {
      if (seat!=='all') await choose('observer',seat);
      await click('mute');
      await page.waitForSelector(action('mute')+'[aria-pressed=false]');
      const before = cues;
      for (const time of ['1','1.45','1.75','2.5','0']) await seek(time);
      assert.equal(cues,before,'跳入不补声');
      // Observe the actual committed UI on every clock change, without
      // accessing playback variables or replacing a browser frame callback.
      const pending = page.evaluate(()=>new Promise(resolve => {
        const rows=[], clock=document.querySelector('#clock');
        const start=performance.now();
        const observer=new MutationObserver(()=>{
          const game=Math.round(Number(clock.textContent.split(':').at(-1))*1000);
          if (!game || rows.at(-1)?.game===game) return;
          rows.push({game,wall:performance.now()-start,
            visible:[...document.querySelectorAll('[data-lens="A"] [data-object]')].map(o=>o.dataset.object)});
          if (game===3999) finish();
        });
        function finish() { observer.disconnect(); clearTimeout(timer); resolve(rows); }
        const timer=setTimeout(finish,25000);
        observer.observe(clock,{subtree:true,childList:true,characterData:true});
      }));
      await page.evaluate(()=>document.readyState);
      await click('play');
      const frames=await pending;
      await settleSound();
      assert.equal(frames.at(-1)?.game,3999,'真实时钟未到断口前');
      assert.ok(frames.every((f,i)=>!i || f.game>frames[i-1].game));
      const stop = await record('正放在缺窗之前停止');
      assert.equal(stop.clock,'00:03.999');
      assert.equal(stop.lenses.length,2);
      assert.ok(stop.lenses.every(l=>l.units.length>0));
      assert.ok(stop.mini.length>0);
      assert.ok(await one('#context '+action('recover')).isEnabled());
      assert.match(await text(seat==='V'?'#rightStats':'#leftStats'),seat==='V'?/55/:/120/);
      if (seat==='U') await shot('10-break');
      assert.equal(await one(action('play')).getAttribute('aria-pressed'),'false');
      const crossings = sounds.map(([id,at,duration,actor,pov])=>{
        const f=frames.find(row=>row.game>=at);
        const visible = seat==='all' || (seat==='V' ? actor==='7#1' : actor!=='7#1'||f.game<1500);
        assert.equal(f.visible.includes(actor),visible,seat+' '+id+' 实际现见');
        const cause = !pov.includes(seat)?'未获准':!visible?'失视':
          f.game-at>=duration*2?'过期':'应播';
        return {id,at,duration,first:f.game,cause};
      });
      const expected = crossings.filter(c=>c.cause==='应播').length;
      run.realAudio.push({seat,sources:cues-before,expected,crossings,frames});
      assert.equal(cues-before,expected,'实测帧对应的提示声节点数量');
    }
    await choose('observer','U');
    await seek('1.5');
    await fromText('before');
    await checkPoint('00:01.500',0);
    await panel('objects');
    await click('select','7#1');
    const pre = await activate(scene('follow'));
    assert.match(pre.live,/跟随/);
    assert.equal(pre.lenses[0].follow,'7#1');
    assert.equal(pre.lenses.length,2);
    assert.ok(pre.lenses.every(l=>l.units.some(u=>u.object==='7#1' && u.selected==='true')));
    await click('play');
    await page.waitForFunction(()=>!document.querySelector('#scene [data-object="7#1"]'));
    const loss = await record('从失视同刻第 0 组正放，核对即时播报');
    assert.equal(loss.live,'失去视野');
    assert.equal(loss.lenses.length,2);
    assert.ok(loss.lenses.every(l=>!l.follow && !l.units.some(u=>u.object==='7#1')));
    assert.ok(!loss.mini.includes('7#1'));
    await click('play');
    assert.equal(await one(action('play')).getAttribute('aria-pressed'),'false');
    // Keep the real-time sound checks above. Reopen after installing a browser
    // clock to compare two paint schedules. Only the UI changes replay state.
    await page.goto('about:blank');
    const startTime = Date.UTC(2026,0,1);
    await page.clock.install({time:new Date(startTime)});
    await page.goto(entry);
    await page.clock.pauseAt(new Date(startTime+60000));
    assert.equal(await page.evaluate(()=>navigator.onLine),false);
    await record('重新打开独立样例，冻结浏览器时钟');
    await choose('speed','2');
    await click('dual');
    for (const [seat,expected] of seats) {
      if (seat!=='all') await choose('observer',seat);
      await click('mute');
      await page.waitForSelector(action('mute')+'[aria-pressed=false]');
      await seek('0');
      const before=cues;
      await click('play');
      await page.clock.runFor(2016);
      await settleSound();
      const stopped=await record('定时刷新 2 倍正放到断口前');
      assert.equal(stopped.clock,'00:03.999');
      assert.equal(await one(action('play')).getAttribute('aria-pressed'),'false');
      run.audio.push({seat,sources:cues-before});
      assert.equal(cues-before,expected,'定时刷新获准的提示声节点数量');
    }
    await choose('observer','U');
    await click('mute');
    await page.waitForSelector(action('mute')+'[aria-pressed=false]');
    await seek('0');
    const initial=cues;
    await click('play');
    await page.clock.fastForward(660);
    await settleSound();
    const expired=await record('迟帧到 1.320 秒，仍见斥候，踏水声已过期');
    assert.equal(expired.clock,'00:01.320');
    assert.ok(expired.mini.includes('7#1'));
    assert.equal(cues-initial,0);
    await page.clock.fastForward(90);
    await settleSound();
    const hammer=await record('迟帧到 1.500 秒，仅工坊完工声仍有效');
    assert.equal(hammer.clock,'00:01.500');
    assert.ok(!hammer.mini.includes('7#1'));
    assert.equal(cues-initial,1);
    await click('play');
    await click('mute');
    for (const schedule of ['逐帧','单次跨帧']) {
      await seek('0.990');
      await panel('objects');
      await click('select','7#1');
      const before = await activate(scene('follow'));
      assert.equal(before.clock,'00:00.990');
      assert.equal(before.lenses[0].center,'5,3.5');
      assert.equal(before.lenses[0].follow,'7#1');
      await click('play');
      if (schedule==='逐帧') {
        await page.clock.runFor(239);
        const last = await record('逐帧正放，失视前仍有末见点');
        assert.equal(last.lenses[0].center,'5.5,3.5');
        assert.equal(last.lenses[0].follow,'7#1');
        await page.clock.fastForward(16);
      } else {
        await page.clock.fastForward(255);
      }
      const stop = await record(schedule+'正放 255 毫秒，游戏跨到 1.500 秒');
      assert.equal(stop.clock,'00:01.500');
      assert.equal(stop.live,'失去视野');
      assert.equal(stop.lenses[0].center,'5.5,3.5');
      assert.equal(stop.lenses[1].center,before.lenses[1].center);
      assert.ok(stop.lenses.every(l=>!l.follow && !l.units.some(u=>u.object==='7#1')));
      assert.ok(!stop.mini.includes('7#1'));
      await click('play');
      assert.equal(await one(action('play')).getAttribute('aria-pressed'),'false');
      if (schedule==='单次跨帧') await shot('10-last-seen');
    }
    // Keep playback running through both native select changes. All schedules
    // use 0.5x, 1x, 0.5x. The odd intervals must keep their half milliseconds.
    run.rateChanges=[];
    const playButton=one(action('play'));
    for (const [from,intervals,middle] of [
      ['0.833',[333,334,333],['00:00.999','00:01.333']],
      ['0.833',[332,334,334],['00:00.999','00:01.333']],
      ['1.433',[33,34,33],['00:01.449','00:01.483']],
      ['1.433',[32,34,34],['00:01.449','00:01.483']],
      ['1.433',[5,34,61],['00:01.435','00:01.469']]
    ]) {
      await seek(from);
      await click('select','7#1');
      const first=await activate(scene('follow'));
      assert.equal(first.lenses[0].follow,'7#1');
      await choose('speed','0.5');
      // Align simulated wall time to a paint boundary. In the last path
      // the first rate change occurs 5 ms later, before the pending frame.
      const now=()=>page.evaluate(()=>performance.now());
      await page.clock.runFor(16 - (await now())%16);
      const t0=await now();
      await click('play');
      const checkpoints=[];
      for (const [i,elapsed] of intervals.entries()) {
        await page.clock.fastForward(elapsed);
        if (elapsed===5) {
          const prior = await record('首次绘制前 5 毫秒');
          assert.equal(prior.clock,'00:01.433');
        }
        if (i<2) await choose('speed',i===0?'1':'0.5');
        const s=await record(from+' 秒起，连续变速 '+intervals.join('/')+'，第 '+(i+1)+' 段结束');
        const dt=await now()-t0;
        assert.equal(dt,intervals.slice(0,i+1).reduce((a,b)=>a+b,0));
        checkpoints.push({dt,clock:s.clock,live:s.live,follow:s.lenses[0].follow,mini:s.mini});
        assert.equal(await playButton.getAttribute('aria-pressed'),'true');
        assert.equal(s.lenses.length,2);
        assert.equal(s.lenses[1].center,first.lenses[1].center);
        if (i<2) {
          assert.equal(s.clock,middle[i]);
          assert.equal(s.lenses[0].follow,'7#1');
          assert.ok(s.mini.includes('7#1'));
        } else {
          assert.equal(s.clock,'00:01.500');
          assert.equal(s.live,'失去视野');
          assert.equal(s.lenses[0].center,'5.5,3.5');
          assert.ok(s.lenses.every(l=>!l.follow && !l.units.some(u=>u.object==='7#1')));
          assert.ok(!s.mini.includes('7#1'));
        }
      }
      run.rateChanges.push({from,intervals,checkpoints});
      if (intervals[0]===333) await shot('10-speed');
      await click('play');
      assert.equal(await playButton.getAttribute('aria-pressed'),'false');
    }
    done();
  }
  async function bounds() {
    start('W09');
    await shot('09-default');
    await click('seek');
    await one('#timeInput').fill('8');
    await one('#locator button[type=submit]').tap();
    await record('8 秒在 6 秒上界之外');
    assert.ok(await focus('#timeInput'));
    assert.match(await text('#timeError'),/6 秒/);
    await closeDialog(action('seek'));
    await checkPoint('00:01.000',1);
    await click('text');
    await shot('09-text',false);
    await closeDialog(action('text'));
    await choose('sample','FG');
    await panel('evidence');
    await click('plan');
    assert.match(await text('#dialog'),/22\s*秒/);
    await closeDialog(action('plan'));
    await hide();
    await choose('mode','ai');
    await shot('09-ai');
    await checkPoint('26:22',1);
    done();
  }
  try {
    await cdp.send('Network.overrideNetworkState',{
      offline:true,latency:0,downloadThroughput:-1,uploadThroughput:-1
    });
    await page.goto(entry);
    assert.equal(await page.evaluate(() => navigator.onLine),false);
    await record('离线冷开');
    if (scenario==='media') await media();
    if (scenario==='sg') await sg();
    if (scenario==='fg') await fg();
    if (scenario==='bounds') await bounds();
  } catch (err) {
    run.failure = {current,attempted,travel,error:err.stack};
    error((current || '载入') + ' ' + attempted + ' ' + err.message.slice(0,180));
    console.error(name,run.failure.error.slice(0,600));
    await shot('error').catch(()=>{});
    await record('失败现场').catch(()=>{});
  } finally {
    await context.close();
  }
}

// Release each temporary Chrome profile before saving or starting another path.
async function isolatedWalk(name, size, method, scenario) {
  const browser = await chromium.launch({channel:'chrome',headless:true});
  const session = {name,version:browser.version(),closed:false};
  report.browserSessions.push(session);
  try {
    report.browser ??= session.version;
    assert.equal(session.version,report.browser,'各路 Chrome 版本须相同');
    assert.deepEqual(files(),report.before,'各路受验文件须相同');
    assert.equal(sha(fgSource),report.contractBefore,'各路 FG-01 契约须相同');
    await walk(browser,name,size,method,scenario);
  } finally {
    await browser.close();
    session.closed = true;
    save();
  }
}

async function main() {
  console.log(out);
  report.browserSessions = [];
  try {
    await isolatedWalk('sound',[1440,900],'mouse','media');
    for (const [family,size,method] of [
      ['wide',[1440,900],'mouse'],['narrow',[390,844],'tap'],
      ['wide-key',[1440,900],'keys'],['narrow-key',[390,844],'keys']
    ]) {
      // Keep a single foreground browser context for native touch and focus.
      for (const scenario of ['sg','fg']) await isolatedWalk(family+'-'+scenario,size,method,scenario);
    }
    for (const size of [[320,568],[768,1024],[1024,768],[844,390],[720,450]])
      await isolatedWalk(size.join('x'),size,'tap','bounds');
  } catch (err) {
    report.errors.push('浏览器路径未完成 ' + err.message);
    throw err;
  } finally {
    report.end = new Date().toISOString();
    report.after = files();
    report.contractAfter = sha(fgSource);
    if (report.contractAfter!==report.contractBefore) report.errors.push('运行期间 FG-01 契约发生改变');
    if (JSON.stringify(report.before)!==JSON.stringify(report.after)) report.errors.push('运行期间版本发生改变');
    report.pass = !report.errors.length && report.runs.length===14 &&
      report.browserSessions.length===14 && report.browserSessions.every((s,i)=>
        s.closed && s.version===report.browser && s.name===report.runs[i].name) &&
      report.runs.every(r=>r.cases.join() === (r.name.endsWith('sg') ? 'W01,W02,W03' :
        r.name.endsWith('fg') ? 'W04,W05,W06,W07,W08' : r.name==='sound' ? 'W10' : 'W09'));
    save();
    console.log(report.pass?'PASS':'FAIL', report.errors, report.runs.map(r=>[r.name,r.cases.length,r.steps.length]));
    if (!report.pass) process.exitCode = 1;
  }
}
main().catch(error => {console.error(error); process.exitCode = 1;});
