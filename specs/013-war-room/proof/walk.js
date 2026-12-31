'use strict'
// T019. Only use public controls. DOM reads below measure what the browser presents.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const { join, resolve } = require('node:path')
const { pathToFileURL } = require('node:url')
const { createHash } = require('node:crypto')
const bundled = join(__dirname, '../../../outputs/academy-web-audit/node_modules/playwright-core')
const pw = process.env.PLAYWRIGHT_CORE_PATH ? resolve(process.env.PLAYWRIGHT_CORE_PATH)
  : fs.existsSync(bundled) ? bundled : 'playwright-core'
const { chromium } = require(pw)
const playwright = require(pw + '/package.json').version
const chrome = process.env.CHROME_PATH || process.env.CHROME_BIN ||
  (process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : undefined)
const root = join(__dirname, '..')
const assets = ['prototype/index.html', 'prototype/style.css', 'prototype/app.js',
  ...['core', 'event', 'profile', 'planning', 'simulate', 'team', 'evaluation'].map(x => 'kit/' + x + '.js')]
const local = assets.map(name => pathToFileURL(join(root, name)).href)
const sha = data => createHash('sha256').update(data).digest('hex')
const version = () => Object.fromEntries([...assets, 'proof/walk.js'].map(name =>
  [name, sha(fs.readFileSync(join(root, name)))]))
const out = fs.mkdtempSync(join(process.env.AOE_BROWSER_TMP || '/private/tmp', 'aoe17-browser-'))
const save = (name, data) => fs.writeFileSync(join(out, name), data)
const json = (name, data) => save(name + '.json', JSON.stringify(data, null, 2) + '\n')
const elapsed = start => Math.round(performance.now() - start)
const wide = { width: 1440, height: 960 }
const narrow = { width: 390, height: 844 }
const results = []

async function run(browser, { name, viewport, mode, test }) {
  console.log('START', name)
  const context = await browser.newContext({
    viewport, offline: true, serviceWorkers: 'block', locale: 'zh-CN', deviceScaleFactor: 1,
    reducedMotion: 'reduce', timezoneId: 'Asia/Shanghai', isMobile: mode === 'touch', hasTouch: mode === 'touch'
  })
  const started = performance.now(), requests = [], steps = [], errors = []
  const record = { name, viewport, mode, requests, steps, errors }
  results.push(record)
  await context.route('**/*', route => {
    if (local.includes(route.request().url())) return route.continue()
    errors.push('Unexpected resource ' + route.request().url())
    return route.abort()
  })
  context.on('request', r => {
    requests.push(r.url())
    if (!local.includes(r.url())) errors.push('Unexpected request ' + r.url())
  })
  context.on('requestfailed', r => errors.push('Failed request ' + r.url()))
  const page = await context.newPage()
  page.setDefaultTimeout(15000)
  page.on('pageerror', e => errors.push(String(e)))
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()) })
  page.on('websocket', w => errors.push('Websocket ' + w.url()))

  const $ = s => page.locator(s)
  const text = async (s = 'body') => (await $(s).innerText()).replace(/\s+/g, ' ').trim()
  const see = async (s, ...patterns) => {
    await $(s).waitFor({ state: 'visible' })
    const value = await text(s)
    steps.push({ see: s, expect: patterns.map(String), value: value.slice(0, 1800) })
    for (const pattern of patterns) assert.match(value, pattern)
    return value
  }
  const tab = async s => {
    const el = $(s)
    await el.waitFor({ state: 'visible' })
    const bound = await $('a,button,input,select,textarea,summary,[tabindex]').count() + 4
    for (let i = 0; i < bound; ++i) {
      if (await el.evaluate(node => node === document.activeElement)) return i
      await page.keyboard.press('Tab')
    }
    assert.fail('Tab cannot reach ' + s)
  }
  // Never focus a target programmatically. Keyboard runs reach every control with Tab.
  async function action(kind, s, value) {
    const el = $(s), start = performance.now()
    const step = { kind, s, value }
    steps.push(step)
    await el.waitFor({ state: 'visible' })
    assert(await el.isEnabled(), 'Disabled ' + s)
    if (mode === 'keys') step.tabs = await tab(s)
    if (kind === 'act') {
      if (mode === 'keys') {
        const toggle = await el.evaluate(node => ['checkbox', 'radio'].includes(node.type))
        await page.keyboard.press(toggle ? 'Space' : 'Enter')
      } else if (mode === 'touch') await el.tap()
      else await el.click()
      if (s === '#open' && !(await $('#sheet').isVisible())) await $('#sheetTitle').waitFor({ state: 'detached' })
    } else if (kind === 'write') {
      if (mode === 'keys') {
        await page.keyboard.press('ControlOrMeta+a')
        await page.keyboard.press('Backspace')
        if (value) await page.keyboard.insertText(value)
      } else {
        if (mode === 'touch') await el.tap()
        await el.fill(value)
      }
      assert.equal(await el.inputValue(), value)
    } else if (kind === 'select') {
      if (mode === 'keys') {
        const options = await el.evaluate(n => [...n.options].filter(o => !o.disabled).map(o => o.value))
        const index = options.indexOf(value)
        assert.notEqual(index, -1, 'No option ' + value + ' in ' + s)
        const delta = index - options.indexOf(await el.inputValue())
        for (let i = 0; i < Math.abs(delta); ++i) {
          if (i) step.tabs += await tab(s)
          await page.keyboard.press(delta < 0 ? 'PageUp' : 'PageDown')
        }
      } else await el.selectOption({ value })
      assert.equal(await el.inputValue(), value)
    }
    step.ms = elapsed(start)
    assert.deepEqual(errors, [])
  }
  async function frame(tag) {
    const prefix = name + '-' + tag
    const size = await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth])
    const png = await page.screenshot({ animations: 'disabled', caret: 'hide' })
    save(prefix + '.png', png)
    const visible = await $('body').innerText()
    save(prefix + '.txt', visible)
    steps.push({ tag, size, png: sha(png), text: sha(visible), atMs: elapsed(started) })
    assert.deepEqual(size, [viewport.width, viewport.width], 'Layout overflow at ' + prefix)
    assert.doesNotMatch(visible, /胜率[^\n]{0,12}\d+(?:\.\d+)?\s*%/)
  }
  const goto = async () => {
    const start = performance.now()
    if (page.url() === local[0]) await page.goto('about:blank')
    await page.goto(local[0])
    assert.equal(await page.evaluate(() => navigator.onLine), false)
    assert.deepEqual([...new Set(requests)].sort(), [...local].sort())
    steps.push({ open: local[0], ms: elapsed(start) })
  }
  try {
    await goto()
    await test({ $, text, see, frame, goto, act: s => action('act', s),
      close: async () => {
        if (mode === 'keys') {
          steps.push({ key: 'Escape' })
          await page.keyboard.press('Escape')
        } else await action('act','#close')
        await $('#sheetTitle').waitFor({ state: 'detached' })
      },
      write: (s, value) => action('write', s, String(value)),
      select: (s, value) => action('select', s, value) })
    assert.deepEqual(errors, [])
    record.ok = true
  } catch (e) {
    record.failure = e.stack
    console.error('FAIL', name, steps.slice(-2), errors)
    await page.screenshot({ path: join(out, name + '-failure.png'), fullPage: true }).catch(() => {})
    await page.content().then(html => save(name + '-failure.html', html)).catch(() => {})
    await $('body').innerText().then(t => save(name + '-failure.txt', t)).catch(() => {})
    throw e
  } finally {
    record.ms = elapsed(started)
    record.actionMs = steps.reduce((n, s) => n + (s.kind ? s.ms || 0 : 0), 0)
    record.tabs = steps.reduce((n, s) => n + (s.tabs || 0), 0)
    await context.close()
    json('steps', results)
  }
  console.log('OK', name, record.ms + 'ms')
}

const cases = {
  P01: { parties: 'A A1 A2\nB B1', sides: ['A','B'], zero: /^A 方 0 B 方 0$/, result: /^A 方 1 B 方 0$/,
    winner: 'A', ban: '#equal', conflict: /人数不等/ },
  P02: { parties: 'A A1 A2\nB B1\nC C1', sides: ['A','B','C'], zero: /^A 方 0 B 方 0 C 方 0$/,
    result: /^A 方 0 B 方 0 C 方 1$/, winner: 'C', ban: '#max2', conflict: /方数超过上限/ }
}

async function plain(t) {
  await t.act('#edit')
  await t.select('#preset', 'custom')
  await t.write('#format', '自办交流赛，地图待裁，选权待定。')
  await t.write('#parties', '甲\n乙')
  await t.act('#open')
  await t.see('#error', /请填写当前状态/)
  await t.write('#state', '半决赛局间')
  await t.act('#open')
  await t.select('#focus', '乙')
  await t.act('#nav-plan')
  await t.see('#plans', /条件/, /方级安排/)
  await t.see('#facts', /半决赛局间/)
  assert.equal(await t.$('#seat').count(), 0)
  await t.frame('conditional')
  await t.act('#nav-sim')
  await t.see('#center', /未分席/)
  assert.equal(await t.$('#check').count(), 0)
  await t.act('#assumeSeats')
  await t.act('#check')
  await t.see('#checkResult', /可接应/, /余量 4000 ms/)
  await t.act('#assumeSeats')
  assert.equal(await t.$('#check').count(), 0)
  await t.act('#save')
  await t.goto()
  await t.act('#load')
  await t.act('#edit')
  for (const [s,v] of [['#format','自办交流赛，地图待裁，选权待定。'],['#parties','甲\n乙'],['#state','半决赛局间']]) {
    assert.equal(await t.$(s).inputValue(), v)
  }
  await t.frame('reopened')
  await t.close()
  await t.act('#edit')
  await t.select('#preset','P01')
  await t.write('#state','已经打完两局')
  await t.act('#open')
  await t.see('#plans', /条件/)
  await t.see('#score', /^A 方 \? B 方 \?$/)
  await t.see('#center', /手录待核/)
  await t.frame('unknown')
}

// Expected values from preflight.md, independent of the JavaScript calculator.
async function boundaries(t) {
  const calc = async (field, n, ...expect) => {
    await t.write(field, n)
    await t.act('#check')
    return t.see('#checkResult', ...expect)
  }
  const base = await calc('#start', 312000, /可接应/, /余量 0 ms/, /最迟起步 \/ ms 312000/, /木材余量 20/)
  for (const [start,slack,status] of [[311999,1,/可接应/],[312001,-1,/越过交接时限/],[313000,-1000,/越过交接时限/]]) {
    await calc('#start', start, new RegExp('余量 ' + slack + ' ms'), status)
    if (start === 312001) await t.frame('late')
    assert.equal(await calc('#start', 312000), base)
  }
  await calc('#loadValue', 59, /超量\s*0\b/)
  assert.equal(await calc('#loadValue', 60), base)
  await calc('#loadValue', 61, /超量\s*1\b/)
  assert.equal(await calc('#loadValue', 60), base)
  await calc('#wood', 79, /木材缺口 1\b/, /木材不足/)
  assert.equal(await calc('#wood', 100), base)
  for (const [s,expected] of [['#double',/木材缺口 60\b/],['#ack',/未确认/],['#range',/到达跨线/],['#geometry',/最迟起步 \/ ms 未知/]]) {
    await t.act(s)
    await t.act('#check')
    await t.see('#checkResult', expected, /保持原岗/)
    await t.act(s)
    await t.act('#check')
    assert.equal(await t.text('#checkResult'), base)
  }
  await t.frame('restored')
}

async function simulate(t, c) {
  await t.act('#nav-sim')
  await t.act('#pin-reserve')
  await t.see('#checkResult', /余量 0 ms/)
  await t.act('#pin-front')
  await t.see('#checkResult', /余量 4000 ms/)
  await boundaries(t)
  let original
  for (const changed of [false, true]) {
    await t.act('#fork')
    for (const side of c.sides) {
      const move = side === 'A' ? 'support' : changed && side === c.sides.at(-1)
        ? (side === 'C' ? 'claim' : 'withdraw') : 'ai'
      await t.select('#move', move)
      await t.act('#seal')
      assert.doesNotMatch(await t.text('#branches'), /第 1 轮揭晓|A 接应|B 佯动|C 转占备用区/)
    }
    await t.act('#advance')
    await t.see('#score', c.zero)
    const branch = await t.see('#branches', /第 1 轮揭晓/, /本方余木 20/, changed
      ? (c.sides.length === 3 ? /C 转占备用区.*退回本区/ : /B 撤退.*恢复原岗/) : /完成交接 · 备用区/)
    if (!changed) original = branch
    await t.frame(changed ? 'second' : 'first')
  }
  await t.act('#compare')
  await t.see('#comparison', /首差 · 第 1 轮/, /本方余木 20.*本方余木 20/)
  await t.frame('compared')
  await t.act('#undo')
  assert.equal(await t.text('#branches'), original)
  assert.equal(await t.$('#comparison').count(), 0)
  await t.see('#score', c.zero)
  await t.frame('undone')
  if (c.sides.length === 3) {
    for (const side of ['B','A']) {
      await t.select('#focus',side)
      await t.see('#checkResult', /退路 备用区/)
      await t.act('#third')
      await t.act('#check')
      await t.see('#checkResult', /退路 退回本区/)
    }
  }
}

async function team(t,c) {
  const message = '演练报点，前哨换线'
  await t.act('#nav-team')
  await t.select('#sender', 'A1')
  await t.select('#recipient', 'A2')
  await t.write('#message', message)
  await t.act('#send')
  await t.act('#deliver')
  assert(!(await t.text('#inbox')).includes(message))
  await t.act('#receive')
  await t.see('#inbox', /前哨换线/)
  await t.act('#acknowledge')
  await t.see('#inbox', /已确认/, /前哨换线/)
  await t.frame('received')
  await t.act('#takeRight')
  await t.see('#inbox', /访问受限/)
  assert(!(await t.text('#inbox')).includes(message))
  await t.act('#reissue')
  await t.see('#inbox', /暂无可见报点/)
  await t.select('#recipient', 'B1')
  await t.see('#inbox', /暂无可见报点/)
  assert(await t.$('#send').isDisabled())
  if (c.sides.length === 3) {
    await t.select('#recipient', 'C1')
    assert(await t.$('#send').isDisabled())
    await t.act('#link')
    assert(await t.$('#send').isEnabled())
    await t.select('#recipient', 'B1')
    assert(await t.$('#send').isDisabled())
  }
  await t.act('#p08')
  const panel = '#sheet .card'
  await t.see(panel, /已送达/)
  assert.doesNotMatch(await t.text(panel), /乙换线/)
  await t.select('#p08Cut','104000/2')
  await t.see(panel, /已收取/, /乙换线/)
  await t.select('#p08Space','personal')
  await t.see(panel, /个人材料/, /本人评议/)
  await t.select('#p08Space','team')
  assert.doesNotMatch(await t.text(panel), /本人评议/)
  await t.select('#p08Cut','104000/?')
  await t.see(panel, /无可见引用/)
  await t.select('#p08Cut','104999/9')
  await t.select('#p08Role','observer')
  assert.doesNotMatch(await t.text(panel), /第一轮开始|乙换线/)
  await t.select('#p08Cut','105000/0')
  await t.see(panel, /第一轮开始/, /无可见引用/)
  await t.frame('observer')
  await t.close()
}

async function result(t,c) {
  await t.act('#nav-result')
  await t.select('#winner', c.winner)
  await t.act('#report')
  await t.see('#score', c.zero)
  await t.see('#outcome', /待判/)
  await t.see('#facts', /已耗地图 —/)
  await t.frame('pending')
  await t.act('#confirm')
  await t.see('#score', c.result)
  await t.see('#current', /M2/)
  await t.see('#facts', /已耗地图 M1/)
  const frozen = await t.see('#firstPlan', /M1/, /A1 前哨 · A2 后备/)
  await t.see('#nextPlan', /M2/, /A1 后备 · A2 前哨/)
  if (c.sides.length === 3) await t.see('#nextPlan', /守本区，不假定外路可用/)
  await t.frame('confirmed')
  await t.act('#paused')
  assert.equal(await t.$('#firstPlan,#nextPlan').count(),0)
  await t.act('#paused')
  await reopen(t)
  assert.equal(await t.text('#firstPlan'),frozen)
  await t.act('#nav-plan')
  await t.see('#plans', /A2.{0,6}前哨/, /A1.{0,6}后备/)
  await t.act('#nav-result')
  await t.act('#retract')
  await t.see('#score', c.zero)
  await t.see('#current', /M1/)
  await t.see('#facts', /已耗地图 —/)
  assert.equal(await t.$('#nextPlan').count(),0)
  await t.frame('retracted')
  for (const forbidden of [true,false]) {
    await t.act('#edit')
    assert.equal(await t.$(c.ban).isChecked(), !forbidden)
    await t.act(c.ban)
    await t.act('#open')
    if (forbidden) {
      await t.see('#current', c.conflict)
      assert.equal(await t.$('#plans').count(), 0)
    } else {
      await t.see('#current', /M1/)
      await t.see('#score', c.zero)
    }
    await t.frame(forbidden ? 'conflict' : 'recovered')
  }
  await t.act('#nav-result')
  await t.act('#history')
  await t.see('dialog[open]', /M1/, /撤销确认/, c.conflict, c.winner === 'A' ? /A 1 B 0 已耗 M1/ : /A 0 B 0 C 1 已耗 M1/)
  await t.frame('history')
  await t.close()
  await t.act('#lesson')
  await t.see('#sheet', /首差 交接/, /331000/)
  await t.act('#late')
  await t.see('#sheet', /首差 无可归因差异/, /330000/)
  await t.frame('lesson')
  await t.close()
}

async function returnPath(t, c) {
  await t.act('#nav-return')
  const trail = ['#knowledge','#training','#drill']
  const start = c.sides.length === 2 ? 'bp-6' : 'bp-7'
  const rev = c.sides.length === 2 ? 12 : 13
  const layers = [
    [/^原局/, /300000 ms \/ 1/, /50, 50 × 2/, /渡口 \/ 1/],
    [/^知识与 Wiki/, /300000 ms \/ 2/, /50, 50 × 2/, /渡口 \/ 1/],
    [/^异局训练/, /308000 ms \/ 3/, /18, 67 × 1/, /练习岗 \/ 2/],
    [/^推演/, /312000 ms \/ 4/, /60, 75 × 2/, /练习岗 \/ 2/]
  ]
  const anchors = []
  for (let i = 0; i < layers.length; ++i) {
    if (i) await t.act(trail[i-1])
    const value = await t.see('#anchor', ...layers[i], /A2 \/ 1/, new RegExp('demo-1 · ' + rev))
    anchors.push(value)
    const session = anchors[0].match(/只读原局-1-(\d+)/)[1]
    const origin = (i < 2 ? '只读原局-1-' : '异局训练题-1-') + session
    assert(value.includes(origin + ' / ' + (i < 2 ? start : '练习-2')))
  }
  assert.equal(new Set(anchors).size, 4)
  await t.frame('drill')
  for (let i = 2; i >= 0; --i) {
    await t.act('#back')
    assert.equal(await t.see('#anchor'), anchors[i])
  }
  await t.frame('returned')
  for (const s of trail) await t.act(s)
  await t.act('#revoke')
  await t.act('#back')
  const denied = await t.see('#anchor', /原路返回受限/)
  assert.doesNotMatch(denied, /局号与开局|时点与顺序|对象与代次/)
  await t.frame('restricted')
  await t.select('#focus','B')
  assert.equal(await t.text('#anchor'), denied)
}

// D09. Distinguish a local duty from movement by the relief runner.
async function localCard(t, tag, goal) {
  await t.act('#center .controls summary')
  const card = await t.see('#center .controls', goal, /接应木材 \/ 负荷 0 \/ 不适用/,
    /通知 不适用/, /接替 不适用/, /最迟起步 不适用/)
  assert.doesNotMatch(card, /312000|渡口直行|经备用区|到位报接管|核窗口与路线|交接完成/)
  assert.equal(await t.$('#center .routes').count(), 0)
  await t.see('#center .legend', /本区任务/)
  assert.doesNotMatch(await t.text('#center'), /抵达|渡口直行|经备用区|05:26/)
  await t.frame(tag)
  await t.act('#pin-reserve')
  await t.see('#center .legend', /本区任务/)
  assert.equal(await t.$('#center .routes').count(), 0)
  if (tag === 'hold') {
    await t.act('#tree')
    await t.act('#level-7')
    const data = await t.see('#levelDetail', /最迟起步 不适用/, /通知 不适用/)
    assert.doesNotMatch(data, /312000|渡口直行|经备用区|交接完成/)
    await t.close()
  }
}

async function chain(t, preset) {
  const c = cases[preset]
  const note = '合成演练 ' + preset + ' 首局赛前'
  await t.act('#edit')
  await t.select('#preset', preset)
  await t.write('#parties', c.parties)
  await t.write('#state', note)
  assert.equal(await t.$('#atOpening').isChecked(), false)
  await t.act('#atOpening')
  await t.act('#open')
  await t.see('#score', c.zero)
  await t.act('#save')
  await t.goto()
  await t.act('#load')
  await t.act('#edit')
  assert.equal(await t.$('#state').inputValue(), note)
  assert.equal(await t.$('#parties').inputValue(), c.parties)
  await t.close()
  await t.frame('opened')
  await t.act('#profile')
  for (const side of c.sides) {
    await t.select('#profileSide',side)
    await t.see('#sheet', /当届 · 团队/, /历史 · 团队/, /当届 · 个人/, /历史 · 个人/, /无可比机会/)
  }
  await t.select('#profileSide','A')
  await t.act('#toggleDemo')
  await t.see('#sheet', /自选北口 3\/4/, /机会 5/)
  await t.act('#toggleDemo')
  assert.doesNotMatch(await t.text('#sheet'), /自选北口 3\/4/)
  await t.close()
  await t.select('#access','live')
  assert.equal(await t.$('#plans').count(),0)
  assert(await t.$('#nav-sim').isDisabled())
  await t.select('#access','drill')
  await t.act('#nav-plan')
  for (const side of [...c.sides.slice(1),'A']) {
    await t.select('#focus', side)
    await t.see('#plans', new RegExp(side + '1'))
  }
  await t.act('#nav-draft')
  await t.select('#choice','M1')
  await t.act('#pick')
  assert.deepEqual(await t.$('#choice option').allTextContents(), ['M2','M3'])
  await t.select('#choice','M3')
  await t.act('#pick')
  await t.act('#auto')
  await t.see('#current', /M1/)
  await t.see('#inspector', /保护 M1/, /禁用 M3/, /A1 \/ C1/, /A2 \/ C2/, /B1 \/ C1/)
  if (preset === 'P02') await t.see('#inspector', /C1 \/ C1/)
  await t.frame('draft')
  await t.act('#nav-plan')
  await t.act('[data-plan="relief"]')
  await t.select('#seat', 'A2')
  await t.see('#plans', /A2/, /后备/)
  await t.frame('seat')
  const linked = await t.see('#center .legend', /渡口直行/, /05:26 抵达/)
  assert.equal(await t.$('#center .routes').count(), 1)
  for (const [id,goal] of [['hold',/保持生产/],['fortify',/守本区入口/]]) {
    await t.act('#plan-' + id)
    await localCard(t,id,goal)
  }
  await t.act('#plan-relief')
  assert.equal(await t.text('#center .legend'), linked)
  assert.equal(await t.$('#center .routes').count(), 1)
  await t.act('#tree')
  for (let i = 0; i <= 7; ++i) {
    await t.act('[data-level="' + i + '"]')
    await t.see('#levelDetail', new RegExp('^D' + i))
  }
  await t.see('#levelDetail', /A2/, /312000 ms/)
  await t.frame('tree')
  await t.close()
  await team(t,c)
  await simulate(t, c)
  await result(t, c)
  await returnPath(t,c)
  await t.act('#reset')
  await t.see('#score', cases.P01.zero)
  await t.see('#facts', /首局待选图/, /已耗地图 —/)
  await t.see('#footer', /修订 1 /)
  await t.frame('reset')
  await t.act('#nav-sim')
  assert.equal(await t.$('#branch,#comparison').count(), 0)
  assert.equal(await t.$('#start').inputValue(), '308000')
  assert(await t.$('#undo').isDisabled())
  await t.see('#checkResult', /余量 4000 ms/)
  await t.act('#load')
  await t.see('#facts', new RegExp(note))
  await t.see('#score', c.zero)
  await t.act('#nav-sim')
  assert.equal(await t.$('#branch,#comparison').count(), 0)
  if (preset === 'P02') {
    await t.act('#edit')
    await t.write('#parties', 'A A1 A2 A3\nB B1\nC C1')
    await t.act('#open')
    await t.act('#plan-relief')
    await t.select('#seat','A2')
    await t.see('#center .legend', /05:26 抵达/)
    await t.select('#seat','A3')
    await localCard(t,'third-seat',/单守本区，缺援即收/)
    await t.select('#seat','A2')
    await t.see('#center .legend', /05:26 抵达/)
    assert.equal(await t.$('#center .routes').count(), 1)
  }
}

// A closed window must not supply guidance on an adjacent page.
async function closed(t,cause='pending') {
  const msg = await t.see('#windowStatus', /窗口关闭|已共享/)
  assert.equal(await t.$('#firstPlan,#nextPlan,#goPlan').count(),0,cause)
  for (const id of ['#finalized','#authorized']) {
    assert.equal(await t.$(id).isChecked(),false,cause + ' ' + id)
  }
  const locked = cause === 'shared'
  assert.equal(await t.$('#shared').isChecked(),locked,cause)
  if (locked) {
    assert.match(msg,/已共享/)
    assert(await t.$('#shared').isDisabled(),'First sharing must be irreversible in this game')
    assert(await t.$('#authorized').isDisabled())
  }
  if (locked || cause === 'invalid') assert(await t.$('#finalized').isDisabled(),cause)
}

async function reopen(t) {
  await closed(t)
  await t.act('#finalized')
  assert.equal(await t.$('#nextPlan,#firstPlan').count(),0,'finalization alone does not open the window')
  assert.equal(await t.$('#authorized').isChecked(),false)
  await t.act('#authorized')
  await t.see('#windowStatus', /当前窗口开放/)
  await t.see('#nextPlan', /M2/)
}

async function across(t,cause) {
  await closed(t,cause)
  await t.act('#nav-plan')
  assert.equal(await t.$('#plans,#seat,#tree,#rehearse,.routes,[data-plan]').count(),0,cause)
  assert.doesNotMatch(await t.text('#center'),/渡口直行|逐席行动|接应前哨|05:26/)
  await t.act('#nav-draft')
  assert.equal(await t.$('#auto').count(),0,cause)
  assert(await t.$('#choice').isVisible())
  assert(await t.$('#pick').isEnabled())
  assert.doesNotMatch(await t.text('#inspector'),/后续假设/)
  await t.act('#nav-sim')
  assert.equal(await t.$('#branches,#fork,#checkResult,#comparison,.routes').count(),0,cause)
  assert(await t.$('#check').isVisible())
  await t.act('#nav-result')
  await closed(t,cause)
}

async function cold(t,c,cause,beforeShare=false) {
  if (!beforeShare) await t.act('#save')
  await t.goto()
  await t.act('#load')
  await t.see('#score',c.result)
  assert.equal(await t.$('#plans,#tree,#seat').count(),0)
  await t.act('#nav-result')
  await t.see('#current',/M2/)
  await across(t,cause)
  await t.frame(beforeShare ? 'older-save' : 'cold-' + cause)
}

async function correct(t,c,locked) {
  const bWins = c.sides.length === 3 ? /^A 方 0 B 方 1 C 方 0$/ : /^A 方 0 B 方 1$/
  const state = locked ? 'shared' : 'pending'
  const check = async (tag,score) => {
    await t.see('#score',score)
    await t.see('#current',/M2/)
    await t.see('#facts',/已耗地图 M1/)
    await across(t,state)
    await t.frame(state+'-'+tag)
    if (!locked) await reopen(t)
  }
  for (const [tag,winner,score] of [['same',c.winner,c.result],['different','B',bWins]]) {
    const before = await t.text('#footer')
    await t.select('#winner',winner)
    await t.act('#amend')
    assert.notEqual(await t.text('#footer'),before,'Same-winner correction must create a revision')
    await check(tag,score)
  }
  await t.act('#retract')
  await t.see('#score',c.zero)
  await t.see('#outcome',/待判/)
  await t.act('#confirm')
  await check('reconfirmed',c.result)
  await t.act('#retract')
  await t.act('#restart')
  await t.see('#score',c.zero)
  assert(await t.$('#confirm').isDisabled())
  await t.select('#winner',c.winner)
  await t.act('#report')
  await t.act('#confirm')
  await check('restart',c.result)
}

const activePlan = '#plans [data-plan][aria-pressed="true"] strong'
const planTitles = {relief:'接应前哨',hold:'保生产',fortify:'缩短防线'}

async function followPlan(t, id, seat, tag) {
  await t.see('#nextPlan', /M2/, /演练示例/, /A1 后备 · A2 前哨/)
  const title = await t.see('#nextPlan strong')
  assert.equal(title,planTitles[id],'Unexpected plan on the intermission card')
  const label = seat === 'A1' ? 'A1 后备' : 'A2 前哨'
  const fallback = id === 'relief' ? '先核备用区，失守则守本区' : '守本区，不假定外路可用'
  assert.equal(await t.see('#nextFallback'),'退路 · ' + label + ' ' + fallback)
  await t.frame('card-' + tag)
  await t.act('#goPlan')
  assert.equal(await t.see(activePlan),title,'The active plan must match the intermission card')
  assert.equal(await t.$('#plan-' + id).getAttribute('aria-pressed'),'true')
  await t.see('#plans',/A2 前哨/)
  assert.equal(await t.$('#seat').inputValue(),seat)
  const goal = id === 'hold' ? '保持生产' : id === 'fortify' ? '守本区入口' :
    seat === 'A1' ? '接前口，只保一路' : '确认来路，等接替'
  assert.equal(await t.see('#center .controls h3'),goal)
  await t.act('#center .controls summary')
  assert.equal(await t.see('#center .controls details > p:last-child'),fallback)
  await t.frame('go-' + tag)
}

async function gates(t,preset) {
  const c = cases[preset]
  await t.act('#edit')
  await t.select('#preset',preset)
  await t.act('#open')
  await t.act('#nav-draft')
  await t.act('#auto')
  await t.act('#nav-plan')
  await t.act('#plan-fortify')
  await t.see('#plans [aria-pressed="true"] strong',/^缩短防线$/)
  await t.act('#nav-result')
  await t.select('#winner',c.winner)
  await t.act('#report')
  await t.act('#confirm')
  await t.see('#score',c.result)
  await t.see('#nextPlan',/M2/)
  const frozen = await t.see('#firstPlan',/A1 前哨/)
  await followPlan(t,'relief','A1','opening')
  for (const [id,seat] of [['hold','A2'],['fortify','A1'],['relief','A2']]) {
    await t.act('#plan-' + id)
    await t.select('#seat',seat)
    assert.equal(await t.see(activePlan),planTitles[id])
    await t.act('#nav-result')
    await followPlan(t,id,seat,id)
  }
  await t.act('#tree')
  assert.equal(await t.$('#lock,#applyPlan').count(),0)
  await t.close()
  await t.act('#nav-result')
  await t.act('#finalized')
  await across(t,'pending')
  await reopen(t)
  for (const side of [...c.sides.slice(1),'A']) {
    await t.select('#focus',side)
    await across(t,'pending')
    await reopen(t)
  }
  await t.select('#access','live')
  assert.equal(await t.$('#plans,#seat,#tree').count(),0)
  await t.select('#access','drill')
  await t.act('#nav-result')
  await across(t,'pending')
  await reopen(t)
  // Change only one input at a time. A corrected proposal still needs a new grant.
  for (const [field,bad,good] of [['#loadValue',61,60],['#wood',79,100],['#start',312001,308000],['#ack',false,true]]) {
    for (const value of [bad,good]) {
      await t.act('#nav-sim')
      if (field === '#ack') {
        assert.equal(await t.$(field).isChecked(),!value)
        await t.act(field)
      } else await t.write(field,value)
      await t.act('#check')
      assert.equal(await t.$('#checkResult,#fork,.routes').count(),0)
      await t.act('#nav-result')
      await across(t,value===bad?'invalid':'pending')
      if (value === bad) {
        await t.frame('blocked-' + field.slice(1))
        if (field === '#loadValue') {
          await t.select('#focus','B')
          await closed(t,'invalid')
          await t.select('#focus','A')
          await closed(t,'invalid')
          await t.act('#nav-sim')
          assert.equal(await t.$(field).inputValue(),'61')
          await t.act('#nav-result')
        }
      }
    }
    await reopen(t)
    assert.equal(await t.text('#firstPlan'),frozen)
  }
  await correct(t,c,false)
  await t.act('#authorized')
  await across(t,'pending')
  await cold(t,c,'pending')
  await reopen(t)
  assert.equal(await t.$('#firstPlan').count(),0,'No retrospective opening receipt')
  await t.act('#save')
  await t.act('#shared')
  await t.frame('shared')
  await across(t,'shared')
  for (const side of [...c.sides.slice(1),'A']) {
    await t.select('#focus',side)
    await closed(t,'shared')
  }
  await t.act('#edit')
  await t.act('#open')
  await t.act('#nav-result')
  await closed(t,'shared')
  await cold(t,c,'shared',true)
  await correct(t,c,true)
  await cold(t,c,'shared')
  if (preset === 'P02') {
    // In the three-party detour case, local defense outranks relief.
    await t.act('#reset')
    await t.act('#edit')
    await t.select('#preset','P02')
    await t.act('#open')
    await t.act('#nav-draft')
    await t.act('#auto')
    await t.act('#nav-plan')
    await t.act('#pin-reserve')
    await t.see('#center .legend',/经备用区/)
    await t.act('#nav-result')
    await t.select('#winner','C')
    await t.act('#report')
    await t.act('#confirm')
    await followPlan(t,'hold','A1','detour')
    assert.equal(await t.$('#plans [data-plan] strong').first().innerText(),planTitles.hold)
  }
}

// A reopened draft can reach the same revision number by editing rules.
// Only the original opening may produce a first-plan receipt.
async function restoredRevision(t,preset) {
  const c = cases[preset]
  const edits = preset === 'P01' ? ['e','e','e','e','e','e'] : ['e','e','e','e','m','e','em']
  const revision = n => t.see('#footer',new RegExp('修订 ' + n + ' '))
  const report = async () => {
    await t.act('#nav-result')
    await t.select('#winner',c.winner)
    await t.act('#report')
    await t.see('#score',c.zero)
    await t.act('#confirm')
    await t.see('#score',c.result)
  }
  await t.act('#edit')
  await t.select('#preset',preset)
  await t.act('#open')
  await t.act('#nav-draft')
  await t.act('#auto')
  await revision(edits.length + 1)
  const draft = await t.see('#center',/M1/,/C1/,/C2/)
  await t.act('#save')
  await report()
  await t.see('#firstPlan',/接应前哨/,/A1 前哨 · A2 后备/)
  await t.frame('original')
  await t.goto()
  await t.act('#load')
  await revision(1)
  await t.see('#score',c.zero)
  await t.act('#nav-sim')
  await t.write('#loadValue',61)
  await t.act('#check')
  await t.see('#checkResult',/超量 1/)
  await t.frame('overloaded')
  const boxes = {e:'#equal',m:'#max2'}
  const checked = {e:false,m:false}
  for (const [i,entry] of edits.entries()) {
    await t.act('#edit')
    for (const key of entry) {
      await t.act(boxes[key])
      checked[key] = !checked[key]
    }
    for (const key of Object.keys(boxes)) assert.equal(await t.$(boxes[key]).isChecked(),checked[key])
    await t.act('#open')
    await revision(i + 2)
  }
  assert.deepEqual(checked,{e:false,m:false})
  await t.act('#nav-draft')
  assert.equal(await t.text('#center'),draft)
  await t.frame('same-revision')
  await t.act('#nav-sim')
  assert.equal(await t.$('#loadValue').inputValue(),'61')
  await t.write('#loadValue',60)
  await t.act('#check')
  await t.see('#checkResult',/可接应/,/超量 0/)
  await report()
  await closed(t)
  await t.frame('closed')
  await reopen(t)
  await t.see('#nextPlan',/M2/,/接应前哨/)
  await t.frame('reauthorized')
  assert.equal(await t.$('#firstPlan').count(),0,'A revision number cannot restore an opening receipt')
}

async function main() {
  console.log('EVIDENCE', out)
  const matrix = [{ name: 'plain', viewport: wide, mode: 'keys', test: plain }]
  for (const [layout, viewport, mode] of [['wide',wide,'mouse'],['narrow',narrow,'touch'],['keys',wide,'keys']]) {
    for (const preset of Object.keys(cases)) matrix.push({
      name: preset + '-' + layout, viewport, mode, test: t => chain(t,preset)
    })
  }
  for (const preset of Object.keys(cases)) matrix.push({
    name: preset + '-gates', viewport: wide, mode: 'mouse', test: t => gates(t,preset)
  })
  for (const [preset,viewport] of [['P01',wide],['P02',narrow]]) matrix.push({
    name: preset + '-revision', viewport, mode: 'keys', test: t => restoredRevision(t,preset)
  })
  const filter = process.argv.slice(2)
  for (const name of filter) assert(matrix.some(x => x.name === name), 'Unknown case ' + name)
  const before = version()
  const args = ['--disable-gpu', '--disable-gpu-rasterization', '--num-raster-threads=1',
    '--disable-skia-runtime-opts', '--disable-lcd-text']
  const browser = await chromium.launch({ executablePath: chrome, headless: true, args })
  try {
    const environment = { node: process.version, playwright, chrome: browser.version(), args, offline: true,
      time: new Date().toISOString(), sources: before, selected: filter }
    json('environment', environment)
    for (const entry of matrix) if (!filter.length || filter.includes(entry.name)) await run(browser, entry)
    assert.deepEqual(version(), before, 'Sources changed during the run')
    const passed = results.map(({ name, mode, viewport, ms, actionMs, tabs, steps }) =>
      ({ name, mode, viewport, ms, actionMs, tabs, frames: steps.filter(s => s.tag).length }))
    json('result', { ...environment, passed })
    console.log('PASS', passed.map(x => x.name).join(', '))
  } finally {
    await browser.close()
  }
}
main().catch(e => {
  console.error(e)
  process.exitCode = 1
})
