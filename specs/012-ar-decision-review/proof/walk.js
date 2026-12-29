'use strict'
// Offline browser checks. Read only the shipped page, interact through its controls.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const os = require('node:os')
const { join, resolve } = require('node:path')
const { pathToFileURL } = require('node:url')
const { createHash } = require('node:crypto')
// Local audit dependencies are not distributed with the prototype. No installer is invoked.
const bundled = join(__dirname, '../../../outputs/academy-web-audit/node_modules/playwright-core')
const core = process.env.PLAYWRIGHT_CORE_PATH
  ? resolve(process.env.PLAYWRIGHT_CORE_PATH) : fs.existsSync(bundled) ? bundled : 'playwright-core'
const { chromium } = require(core)
const { version: playwright } = require(core + '/package.json')
const chrome = process.env.CHROME_PATH || process.env.CHROME_BIN ||
  (process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : undefined)
const sha = data => createHash('sha256').update(data).digest('hex')
const prototype = join(__dirname, '../prototype')
const sources = ['app.js', 'index.html', 'map.js', 'model.js', 'style.css']
const local = sources.map(name => pathToFileURL(join(prototype, name)).href)
const version = () => ({
  prototype: sha(Buffer.concat(sources.flatMap(name => [
    Buffer.from(name + '\0'), fs.readFileSync(join(prototype, name)), Buffer.from('\0')
  ]))),
  walk: sha(fs.readFileSync(__filename))
})
const smoke = process.argv[2] === '--smoke'
assert.deepEqual(process.argv.slice(2), smoke ? ['--smoke'] : [])
const out = fs.mkdtempSync(join(process.env.AOE_BROWSER_TMP || os.tmpdir(), 'aoe16-browser-'))
const save = (name, data) => fs.writeFileSync(join(out, name), data)
const json = (name, data) => save(name + '.json', JSON.stringify(data, null, 2))
const wide = { width: 1440, height: 960 }
const narrow = { width: 390, height: 844 }
const cell = (x, y) => '[data-cell="' + x + ',' + y + '"]:visible'
const field = name => '#answer [name="' + name + '"]'
const signal = name => field('signals') + '[value="t.' + name + '"]'
const layer = name => '[data-layer="' + name + '"]'
const tool = name => '[data-map="' + name + '"]'
const evidence = []
const errors = []
let browser

async function run(label, viewport, mode, variants, test, duringWatch) {
  console.log('START', label)
  const context = await browser.newContext({
    viewport, deviceScaleFactor: 1, offline: true, serviceWorkers: 'block',
    reducedMotion: 'reduce', locale: 'zh-CN', timezoneId: 'Asia/Shanghai',
    isMobile: mode === 'touch', hasTouch: mode === 'touch'
  })
  const requests = [], log = [], steps = []
  const record = { label, viewport, mode, variants, requests, log, steps }
  evidence.push(record)
  const fail = message => errors.push(label + ': ' + message)
  await context.route('**/*', route => {
    const url = route.request().url()
    if (local.includes(url)) return route.continue()
    fail('outside fixture ' + url)
    return route.abort()
  })
  // Record brief watch states before navigation finishes, even on a busy machine.
  await context.addInitScript(v => {
    if (v) window.lessonVariants = v
    window.walkStates = []
    new MutationObserver(() => {
      const root = document.getElementById('app')
      if (!root?.dataset.state) return
      const key = root.dataset.state + '/' + root.dataset.question
      if (window.walkStates.at(-1)?.key !== key) {
        window.walkStates.push({ key, text: root.innerText })
      }
    }).observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: ['data-state'] })
  }, variants)
  const page = await context.newPage()
  page.setDefaultTimeout(30000)
  page.on('pageerror', e => fail(String(e)))
  page.on('console', m => {
    log.push([m.type(), m.text()])
    if (m.type() === 'error') fail(m.text())
  })
  page.on('request', r => {
    requests.push(r.url())
    if (!local.includes(r.url())) fail('unexpected request ' + r.url())
  })
  page.on('requestfailed', r => fail('load failed ' + r.url()))
  page.on('websocket', w => fail('websocket ' + w.url()))
  const ui = {
    page, mode, label, record, $: s => page.locator(s),
    async state(name, question) {
      const selector = '#app[data-state="' + name + '"]' + (question ? '[data-question="' + question + '"]' : '')
      await page.locator(selector).waitFor({ state: 'attached', timeout: 12000 })
      steps.push(selector)
    },
    async text(selector = 'body') {
      return (await page.locator(selector).innerText()).replace(/\s+/g, ' ').trim()
    },
    async has(...patterns) {
      const text = await this.text()
      for (const pattern of patterns) assert.match(text, pattern)
    },
    async lacks(...patterns) {
      const text = await this.text()
      for (const pattern of patterns) assert.doesNotMatch(text, pattern)
    },
    async absent(selectors) {
      assert.equal(await page.locator(selectors).count(), 0, 'unexpected ' + selectors)
    },
    async tab(selector) {
      const el = page.locator(selector)
      await el.waitFor({ state: 'visible' })
      const limit = await page.locator('a,button,input,select,textarea,[tabindex]').count() + 3
      for (let i = 0; i < limit; ++i) {
        if (await el.evaluate(e => document.activeElement === e)) {
          steps.push({ tab: selector, presses: i })
          return
        }
        await page.keyboard.press('Tab')
      }
      assert.fail('Tab cannot reach ' + selector)
    },
    async act(s) {
      steps.push(s)
      const el = page.locator(s)
      if (mode === 'touch') await el.tap()
      else if (mode === 'keys') {
        await this.tab(s)
        await page.keyboard.press(await el.evaluate(e => e.type === 'checkbox') ? 'Space' : 'Enter')
      } else await el.click()
    },
    async chooseCell(x, y) {
      if (mode !== 'keys') return this.act(cell(x, y))
      await this.tab('[data-cell][tabindex="0"]')
      const [a, b] = (await this.focus())[3].split(',').map(Number)
      for (let i = 0; i < Math.abs(x - a); i++) await page.keyboard.press(x > a ? 'ArrowRight' : 'ArrowLeft')
      for (let i = 0; i < Math.abs(y - b); i++) await page.keyboard.press(y > b ? 'ArrowDown' : 'ArrowUp')
      assert.equal((await this.focus())[3], [x, y].join(','))
      steps.push({ keys: [a, b], to: [x, y] })
      await page.keyboard.press('Enter')
    },
    async type(name, text) {
      const s = field(name)
      steps.push(s)
      if (mode === 'keys') {
        await this.tab(s)
        await page.keyboard.insertText(text)
      } else await page.locator(s).fill(text)
      assert.equal(await page.locator(s).inputValue(), text)
    },
    async frame(name) {
      const prefix = label + '-' + name
      await page.evaluate(() => document.fonts.ready)
      const size = await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth])
      assert.deepEqual(size, [viewport.width, viewport.width], 'viewport, page width')
      const png = await page.screenshot({ fullPage: true, animations: 'disabled', caret: 'hide' })
      save(prefix + '.png', png)
      const ax = await page.locator('body').ariaSnapshot()
      save(prefix + '.aria.txt', ax)
      const shot = { name, width: size[0], png: sha(png), ax: sha(ax), focus: await this.focus() }
      steps.push(shot)
      return shot
    },
    async exposure(name) {
      const shot = await this.frame(name)
      const prefix = label + '-' + name
      const html = await page.content()
      save(prefix + '.html', html)
      const surface = await page.evaluate(() => {
        const identity = el => el && [el.tagName, el.id, el.dataset.cell, el.name, el.type]
        const visible = [...document.querySelectorAll('button,a,input,select,textarea,[tabindex]')]
          .filter(el => el.getClientRects().length)
          .map(el => {
            const { x, y, width, height } = el.getBoundingClientRect()
            const hit = document.elementFromPoint(x + width / 2, y + height / 2)
            return [identity(el), x, y, width, height, el.value, el.checked, el.disabled,
              identity(hit?.closest('button,a,input,select,textarea,[tabindex]'))]
          })
        return { visible, url: location.href, local: { ...localStorage }, session: { ...sessionStorage } }
      })
      json(prefix + '-surface', surface)
      assert.deepEqual([surface.local, surface.session], [{}, {}])
      return { ...shot, dom: sha(html), surface: sha(JSON.stringify(surface)),
        requests: [...requests].sort(), log: [...log] }
    },
    async focus() {
      return page.evaluate(() => {
        const e = document.activeElement
        return [e.tagName, e.id, e.getAttribute('name'), e.getAttribute('data-cell'), e.getAttribute('aria-label')]
      })
    }
  }
  try {
    await page.goto(local[1])
    if (duringWatch) await duringWatch(ui)
    await ui.state('open', 'T1')
    const first = await page.evaluate(() => window.walkStates[0])
    assert.equal(first.key, 'watch/T1')
    assert.match(first.text, /观看中/)
    assert.match(first.text, /红方/)
    steps.push(first)
    assert.equal(await page.evaluate(() => navigator.onLine), false)
    assert.deepEqual([...requests].sort(), [...local].sort())
    await test(ui)
    assert.deepEqual(errors, [])
    console.log('OK', label)
  } catch (e) {
    console.error('FAIL', label, steps.slice(-5), errors)
    console.error(await ui.text().catch(() => 'page unavailable'))
    await page.screenshot({ path: join(out, label + '-failure.png'), fullPage: true }).catch(() => {})
    await page.content().then(html => save(label + '-failure.html', html)).catch(() => {})
    throw e
  } finally {
    await context.close()
    json('steps', evidence)
  }
}

async function freeze(t) {
  await t.state('open', 'T1')
  await t.has(/12:04/, /12:20/, /100/, /作业点/)
  await t.lacks(/t\.(order|check|leave|seen|hidden)|12:(05|36|40|48|52)|主金|替代点|五人|93\.25/)
  await t.absent('#lookup,#reveal,#next,#site-A,#branch,#undo,[data-cell][aria-current],.fm-flag,[data-layer]')
  assert.equal(await t.$('[data-cell]').count(), 63)
  assert.equal(await t.$('[data-cell][aria-label*="作业点"]').count(), 3)
  assert.equal(await t.$(field('confidencePct')).inputValue(), '')
}

async function sealed(t, question = 'T1') {
  await t.absent('#compare,#next,#branch,#why,#site-A,#undo,#first,.fm-flag,[data-layer]')
  const all = await t.$('#app').evaluate(node => node.outerHTML)
  const other = question === 'T1'
    ? /t\.(order|keep|check|leave|seen|hidden|old)|12:(05|09|36|40|48|52)|主金|替代点|五人|原局指令|93\.25|假设 C/
    : /t\.(signal|grid|crew|stock|order|seen|hidden)|12:(04|05|48|52)|作业点|施工|93\.25|C 以 95/
  assert.doesNotMatch(all, other)
}

async function pending(t) {
  await t.act('#lost')
  await t.act('#submit')
  await t.state('pending')
  await t.absent('#answer,#submit,#reveal,#redo')
  await sealed(t)
  await t.has(/尚未确认/)
}

async function locked(t) {
  await t.state('locked')
  await t.absent('#answer,#submit,#lookup')
  await sealed(t)
  await t.has(/已锁定/, /回执 R1.*\(4,2\).*70%/, /准备后走四步/)
}

async function unavailable(t) {
  await t.act('#revoke')
  await t.state('unavailable')
  assert.equal((await t.focus())[1], 'reopen')
  await t.absent('#app[data-question],#answer,#resume,#field,#evidence,#submit,#reveal,#lookup,#exit,#next')
  await t.lacks(/12:|4,2|70%|准备后走四步|假设|原局指令/)
  await t.act('#reopen')
}

async function permissions(t) {
  await t.act('#submit')
  assert.equal((await t.focus())[1], 'goal')
  assert.equal(await t.$('#goal').getAttribute('aria-invalid'), 'true')
  await t.type('goal', '未提交的旧目标')
  await t.act('#exit')
  await t.act('#cancel-exit')
  assert.equal(await t.$('#goal').inputValue(), '未提交的旧目标')
  await t.act('#exit')
  await t.act('#confirm-exit')
  await t.state('replay')
  await t.act('#resume')
  await freeze(t)
  assert.equal(await t.$('#goal').inputValue(), '')
  await answer(t)
  await t.$('#confidencePct').fill('101')
  await t.act('#submit')
  assert.equal((await t.focus())[1], 'confidencePct')
  await t.type('confidencePct', '70')
  await pending(t)
  await t.act('#exit')
  await t.state('replay')
  await t.act('#resume')
  await t.state('pending')
  await unavailable(t)
  await t.state('pending')
  await t.act('#lookup')
  await locked(t)
  await t.act('#late')
  await t.act('#reveal')
  await t.has(/正在等待讲评许可/)
  await unavailable(t)
  await locked(t)
  // Wait past the demonstration's 1500 ms reply. A brief stale review is a failure too.
  await t.page.waitForTimeout(1700)
  const history = await t.page.evaluate(() => window.walkStates.map(s => s.key))
  t.record.steps.push(history)
  assert(!history.some(key => key.startsWith('review/')))
  await locked(t)
  await t.frame('late')
  await t.act('#reveal')
  await t.state('review')
  await t.act('#branch')
  await unavailable(t)
  await locked(t)
  await t.act('#reveal')
  await t.act('#redo')
  await freeze(t)
  await answer(t)
  await t.$('#choice').selectOption('keep')
  await t.type('action', '留给原有任务')
  await t.act('#submit')
  await t.state('locked')
  await t.has(/回执 R2.*保留/)
  await t.act('#reveal')
  await t.act('summary:has-text("查看首次锁答")')
  await t.has(/回执 R1.*\(4,2\).*70%/)
}

async function answer(t) {
  await t.chooseCell(4, 2)
  assert.equal(await t.$(field('choice')).inputValue(), 'site')
  await t.type('goal', '在截止前覆盖作业点')
  for (const id of ['signal', 'grid', 'crew', 'stock']) await t.act(signal(id))
  await t.type('reason', '准备后走四步，余时可复查')
  await t.type('action', '工人从起点前往所选格建造')
  await t.type('check', '出发前核对通路和库存')
  await t.type('exit', '若工人被占用则保留投入')
  await t.type('confidencePct', '70')
}

async function dragC(t, end) {
  // A real mouse stream or Chrome mobile input, including interruptions mid-gesture.
  const from = t.$(cell(5, 3))
  const to = t.$(cell(5, 2))
  const { mouse, keyboard } = t.page
  assert.equal(await from.getAttribute('data-handle'), 'true')
  await t.$('.field-frame').scrollIntoViewIfNeeded()
  const center = async el => {
    const r = await el.boundingBox()
    return { x: r.x + r.width / 2, y: r.y + r.height / 2 }
  }
  const a = await center(from), b = await center(to)
  const preview = async () => {
    assert.equal(await t.$('.fm-preview').getAttribute('data-cell'), '5,2')
    assert.match(await t.text('.fm-readout'), /未核/)
  }
  t.record.steps.push({ drag: t.mode, from: a, to: b, end })
  if (t.mode === 'touch') {
    const cdp = await t.page.context().newCDPSession(t.page)
    const touch = (type, ...points) => cdp.send('Input.dispatchTouchEvent', {
      type, touchPoints: points.map((p, id) => ({ ...p, id }))
    })
    try {
      await touch('touchStart', a)
      await touch('touchMove', b)
      await preview()
      if (end === 'second') await touch('touchStart', b, a)
      await touch(end === 'cancel' ? 'touchCancel' : 'touchEnd')
    } finally { await cdp.detach() }
  } else {
    await mouse.move(a.x, a.y)
    await mouse.down()
    await mouse.move(b.x, b.y, { steps: 4 })
    await preview()
    if (end === 'escape') await keyboard.press('Escape')
    if (end === 'outside') {
      const r = await t.$('.field-frame').boundingBox()
      await mouse.move(r.x + r.width + 4, b.y)
      await mouse.move(b.x, b.y)
    }
    await mouse.up()
  }
  await t.absent('.fm-preview,.fm-dragging')
  assert.match(await (end === 'drop' ? to : from).getAttribute('aria-label'), /假设 C/)
}

async function mapCells(t, label) {
  return t.$('[data-cell][aria-label*="' + label + '"]').evaluateAll(
    els => els.map(el => el.dataset.cell).sort()
  )
}

async function originalMap(t) {
  const area = await mapCells(t, '作用域内')
  assert.equal(area.length, 13)
  assert.equal((await mapCells(t, '按时可建')).length, 48)
  assert.deepEqual(await mapCells(t, '原局指令'), ['3,3'])
  assert.deepEqual(await mapCells(t, '假设 C'), ['5,3'])
  return area
}

async function shifted(t, oldArea) {
  const area = await mapCells(t, '作用域内')
  assert.deepEqual(oldArea.filter(p => !area.includes(p)), ['3,3', '4,4', '5,5', '6,4', '7,3'])
  assert.deepEqual(area.filter(p => !oldArea.includes(p)), ['3,2', '4,1', '5,0', '6,1', '7,2'])
  assert.deepEqual(await mapCells(t, '假设 C'), ['5,2'])
  assert.deepEqual(await mapCells(t, '假设 B'), ['4,2'])
  assert.deepEqual(await mapCells(t, '原局指令'), ['3,3'])
  await t.has(/12:17/, /5 步/, /新增 5 格，失去 5 格/)
  assert.match(await t.text('#site-C'), /无评分/)
  assert.match(await t.text('#result'), /停止四点排名/)
}

async function compare(t) {
  const rank = async expected => assert.match(await t.text('#result strong'), expected)
  await rank(/C 以 95 分居首/)
  await t.act('#cap-medium')
  await rank(/B 以 91 分居首/)
  await t.act('#cap-unknown')
  await rank(/待核/)
  await t.act('#cap-high')
  await t.act('#goal-growth')
  await rank(/D 以 93\.25 分居首/)
  await t.act('#goal-balanced')
  await rank(/C 以 95 分居首/)
  const baselineB = await t.text('#site-B')
  const area = await originalMap(t)
  await t.act('#move')
  await t.chooseCell(5, 2)
  await shifted(t, area)
  assert.equal(await t.text('#site-B'), baselineB)
  await t.frame('move')
  await t.act('#why')
  await t.has(/条件已改/, /旧比较已撤下/)
  await t.act('#compare')
  await t.act('#undo')
  await rank(/C 以 95 分居首/)
  assert.deepEqual(await originalMap(t), area)
  await t.act('#move')
  await t.chooseCell(6, 3)
  await t.has(/未占用资源/)
  assert.match(await t.text('#site-C'), /不可建/)
  assert.equal(await t.text('#site-B'), baselineB)
  await t.absent('.fm-area,.fm-path')
  await t.act('#undo')
  await t.act('#delay')
  await rank(/原教学分失效/)
  assert.equal((await mapCells(t, '按时可建')).length, 42)
  await t.act('#delay')
  assert.deepEqual(await originalMap(t), area)
  await t.act('#why')
  await t.has(/未调用模型/, /反例/, /12:14/, /12:16/, /未知/)
  await t.frame('why')
}

async function branches(t) {
  const result = async expected => assert.match(await t.text('#outcome'), expected)
  await t.act('#branch')
  const unassigned = await t.text('#outcome')
  const unreserved = await t.text('#budget-outcome')
  assert.match(unassigned, /尚未选择值守条件.*余 80/)
  assert.match(unreserved, /尚未预约.*余 80/)
  await t.act('#duty-0')
  await result(/12:18.*余 2 秒.*余 20/)
  await t.act('#duty-2000')
  await result(/12:20.*恰好按时.*余 20/)
  await t.act('#duty-2001')
  await result(/12:20\.001.*拒绝占用.*12:18\.001.*余 80/)
  assert.equal(await t.text('#budget-outcome'), unreserved)
  await t.act('#cost-60')
  await t.has(/缺 40/, /拒绝联合/)
  const failed = await t.text('#outcome')
  await t.act('#cost-20')
  await t.has(/刚好可行/, /余 0/, /余 60/)
  assert.equal(await t.text('#outcome'), failed)
  const joint = await t.text('#budget-outcome')
  await t.frame('branch')
  await t.act('#rollback')
  assert.equal(await t.text('#outcome'), unassigned)
  assert.equal(await t.text('#budget-outcome'), joint)
  await t.has(/并行.*余 0/)
  await t.lacks(/缺 40/)
  await t.frame('undo-duty')
  await t.act('#duty-unknown')
  await result(/不预占.*12:08.*余 80/)
  const unknown = await t.text('#outcome')
  await t.act('#rollback-budget')
  assert.equal(await t.text('#outcome'), unknown)
  assert.equal(await t.text('#budget-outcome'), unreserved)
  await t.frame('undo-budget')
}

async function reveal(t) {
  await t.act('#reveal')
  await t.state('review')
  assert.equal((await t.focus())[1], 'prompt')
}

async function exercises(t) {
  const baseline = await originalMap(t)
  for (const [key, tag] of Object.entries({
    area: '作用域内', reachable: '按时可建', path: '示意路线', origin: '原局指令', sites: '假设'
  })) {
    const before = await mapCells(t, tag)
    assert(before.length > 0)
    await t.act(layer(key))
    assert.deepEqual(await mapCells(t, tag), [])
    await t.act(layer(key))
    assert.deepEqual(await mapCells(t, tag), before)
  }
  await t.act('#move')
  for (const end of t.mode === 'touch' ? ['cancel', 'second'] : ['escape', 'outside']) {
    await dragC(t, end)
    assert(await t.$('#undo').isDisabled())
    assert.deepEqual(await originalMap(t), baseline)
  }
  await dragC(t, 'drop')
  await shifted(t, baseline)
  await t.act('#undo')
  await t.act('#move')
  await t.$('#x').fill('9')
  await t.$('#y').fill('2')
  await t.act('#place')
  await t.has(/落点须在图内/)
  assert.deepEqual(await originalMap(t), baseline)
  await t.$('#x').fill('5')
  await t.act('#place')
  await shifted(t, baseline)
  await t.act('#undo')
  await t.act(tool('in'))
  await t.act('#move')
  await t.chooseCell(5, 2)
  await shifted(t, baseline)
  await t.act('#undo')
  await t.act(tool('reset'))
  assert.deepEqual(await originalMap(t), baseline)
}

async function first(t) {
  await freeze(t)
  await sealed(t)
  await t.frame('freeze')
  await t.act('#inspect')
  await t.has(/t\.grid/, /t\.signal/, /t\.crew/, /t\.stock/)
  await t.lacks(/t\.order/)
  await t.act('#inspect')
  await t.act(tool('in'))
  await answer(t)
  await pending(t)
  await t.frame('pending')
  await t.act('#lookup')
  await locked(t)
  await t.act('#deny')
  await t.act('#reveal')
  await locked(t)
  await t.has(/暂不能查看讲评/)
  assert.equal((await t.focus())[1], 'status')
  await t.act('#deny')
  await reveal(t)
  await t.frame('compare')
  await t.act('#inspect')
  await t.has(/t\.order/, /12:05/, /只证下令/)
  await t.act('#inspect')
  await t.act(tool('text'))
  await t.has(/原局指令/, /示意路线/, /作用域内/)
  await t.frame('list')
  await t.act(tool('text'))
  if (t.mode !== 'keys') await exercises(t)
  await compare(t)
  await branches(t)
  await t.act('#back')
  await locked(t)
  assert.equal(await t.text('.fm-top strong'), '2×')
  assert.deepEqual(await mapCells(t, '本人落点'), ['4,2'])
  await reveal(t)
  await t.act('#exit')
  await t.state('replay', 'T1')
  await sealed(t)
  await t.has(/红方/, /12:04/, /第 1 组/, /无声暂停/)
  assert.equal((await t.focus())[1], 'resume')
  assert.equal(await t.text('.fm-top strong'), '1×')
  await t.frame('return')
  if (t.mode === 'mouse') {
    await t.act(tool('in'))
    await t.act('#watch')
    await t.state('replay', 'T1')
    await t.absent('#answer')
    assert.equal(await t.text('.fm-top strong'), '2×')
  }
  await t.act('#resume')
  await locked(t)
  if (t.mode === 'mouse') {
    await t.act(tool('reset'))
    await t.act('#exit')
    await t.state('replay')
    assert.equal((await t.focus())[1], 'resume')
    assert.equal(await t.text('.fm-top strong'), '2×')
    await t.act('#resume')
  }
  await reveal(t)
}

async function pauseSecond(t, destination) {
  await t.state('watch', 'T2')
  await t.act('#watch')
  await t.state('paused', 'T2')
  const stopped = async () => {
    assert.equal(await t.text('.clock'), '12:36')
    assert.equal(await t.text('#watch'), '继续播放')
    await t.has(/5 人离开/)
    await t.absent('#answer,#submit,#reveal,#next,#resume')
    assert.doesNotMatch(await t.$('#app').innerHTML(), /12:(40|48|52)|t\.(check|hidden|seen)|替代点/)
  }
  await stopped()
  // Stay paused for longer than the original 1650 ms automatic advance.
  await t.page.waitForTimeout(1850)
  await stopped()
  await t.frame('paused-' + destination)
  await t.act('#watch')
  await t.state('watch', 'T2')
  await t.state(destination, 'T2')
  assert.equal(await t.text('.clock'), '12:40')
}

async function startSecond(t) {
  await t.act('#next')
  if (t.label === 'wide') await pauseSecond(t, 'open')
  await t.state('open', 'T2')
  const watch = await t.page.evaluate(() => window.walkStates.find(s => s.key === 'watch/T2'))
  assert.match(watch.text, /12:36/)
  assert.doesNotMatch(watch.text, /12:40|12:48|12:52|替代点|库存|4,2/)
  await sealed(t, 'T2')
  await t.absent('[data-cell]')
  await t.has(/5 人离开/, /12:36/, /12:40/, /12:56/)
  await t.lacks(/准备后走四步|4,2|70%|库存/)
  return watch
}

async function answerSecond(t) {
  await t.type('goal', '按时判断是否追加投入')
  await t.act(signal('leave'))
  await t.act(signal('check'))
  if (t.mode === 'keys') {
    await t.tab('#choice')
    // Native select type-ahead, without changing DOM state or invoking a mouse.
    const cdp = await t.page.context().newCDPSession(t.page)
    await cdp.send('Input.dispatchKeyEvent', { type: 'char', text: '时', unmodifiedText: '时', key: '时' })
    await cdp.detach()
    t.record.steps.push({ typeAhead: '时' })
    await t.page.keyboard.press('Tab')
  } else await t.$('#choice').selectOption('check')
  assert.equal(await t.$('#choice').inputValue(), 'check')
  await t.type('reason', '核查和下令共需十四秒')
  await t.type('action', '先核实观察员是否空闲')
  await t.type('check', '另查换线耗时')
  await t.type('exit', '超时则暂时保留')
  await t.type('confidencePct', '65')
  await t.act('#submit')
  await t.state('locked', 'T2')
  await sealed(t, 'T2')
  await t.has(/时间上来得及先查/, /65%/)
}

async function second(t) {
  await startSecond(t)
  await t.frame('time')
  await t.act('#inspect')
  await t.has(/t\.leave/, /t\.check/)
  await t.act('#inspect')
  await answerSecond(t)
  await reveal(t)
  await t.has(/12:52/, /看到 0 人/, /仍未知/)
  await t.lacks(/12:48|t\.hidden|t\.order|库存|95 分/)
  const result = async re => assert.match(await t.text('#result'), re)
  await result(/14 秒.*余 2 秒/)
  await t.act('#switch-2000')
  await result(/16 秒.*恰好按时/)
  await t.act('#switch-3000')
  await result(/17 秒.*晚 1 秒/)
  await t.has(/撤销按时方案/, /12:57/)
  await t.frame('late-switch')
  await t.act('#branch')
  await t.act('#report-busy')
  assert.match(await t.text('#outcome'), /时限已过.*保留/)
  await t.act('#compare')
  await t.act('#switch-0')
  await result(/14 秒.*余 2 秒/)
  await t.act('#branch')
  for (const [report, re] of [['busy', /不能凭.*确认人员身份/], ['empty', /重核时间/], ['unknown', /暂停追加/]]) {
    await t.act('#report-' + report)
    assert.match(await t.text('#outcome'), re)
    await t.has(/看到 0 人/)
  }
  await t.act('#why')
  await t.has(/反驳/, /未调用模型/, /去向.*未证实/)
  await t.act('#inspect')
  await t.has(/t\.seen/, /12:52/)
  await t.lacks(/12:48|t\.hidden|t\.order|库存/)
  await t.frame('time-proof')
  await t.act('#back')
  await t.state('locked', 'T2')
  await sealed(t, 'T2')
  await t.act('#exit')
  await t.state('replay', 'T2')
  await sealed(t, 'T2')
  await t.has(/12:40/, /红方/, /无声暂停/)
  assert.equal((await t.focus())[1], 'resume')
  if (t.label === 'wide') {
    await t.act('#watch')
    await pauseSecond(t, 'replay')
    await sealed(t, 'T2')
  }
  await t.act('#resume')
  await t.state('locked', 'T2')
  await reveal(t)
  await t.act('#first')
  await freeze(t)
  await sealed(t)
  await t.lacks(/65%|核查和下令共需十四秒/)
}

async function markAnchor(t) {
  await t.state('watch', 'T1')
  await t.act(tool('in'))
  await t.chooseCell(4, 2)
  await t.state('watch', 'T1')
  assert.equal((await t.focus())[3], '4,2')
  assert.equal(await t.text('.fm-top strong'), '2×')
}

async function revisit(t) {
  await t.frame('entry')
  await t.act(tool('reset'))
  await answer(t)
  await t.act('#submit')
  await locked(t)
  await reveal(t)
  if (t.label === 'redo') await t.act('#redo')
  else {
    await startSecond(t)
    await answerSecond(t)
    await reveal(t)
    await t.act('#first')
  }
  await freeze(t)
  await sealed(t)
  await t.act('#exit')
  await t.state('replay', 'T1')
  await sealed(t)
  await t.has(/红方/, /第 1 组/, /无声暂停/)
  assert.equal(await t.text('.clock'), '12:04')
  assert.equal(await t.text('.fm-top strong'), '2×')
  assert.equal((await t.focus())[3], '4,2')
  assert.equal(await t.$('[data-cell][tabindex="0"]').getAttribute('data-cell'), '4,2')
  await t.frame('restored')
}

async function blindSecond(t, expected) {
  const seen = { watch: await startSecond(t), frozen: await t.exposure('T2-freeze') }
  await t.act('#inspect')
  seen.source = await t.exposure('T2-source')
  await t.act('#inspect')
  await answerSecond(t)
  seen.locked = await t.exposure('T2-locked')
  const variant = t.record.variants.T2
  json(t.label + '-T2-blind', seen)
  const visibleChange = ['T.switch', 'T.switchExact'].includes(variant)
  if (visibleChange) {
    assert.notEqual(seen.frozen.dom, expected.frozen.dom)
    assert.notEqual(seen.frozen.png, expected.frozen.png)
  } else if (expected) assert.deepEqual(seen, expected, variant + ' blind signals changed')
  await reveal(t)
  const initial = variant === 'T.switch' ? /晚 1 秒/ : variant === 'T.switchExact' ? /恰好按时/ : /余 2 秒/
  assert.match(await t.text('#result'), initial)
  await t.act('#why')
  await t.has(variant === 'T.result' ? /看到 3 人.*支持/ : /看到 0 人.*反驳/)
  await t.lacks(/12:48|t\.hidden|t\.order|库存/)
  await t.frame('T2-authorized')
  return seen
}

async function blindFirst(t, expected) {
  const seen = {}
  await freeze(t)
  await sealed(t)
  seen.watch = t.record.steps.find(step => step.key === 'watch/T1')
  seen.frozen = await t.exposure('frozen')
  await t.act('#inspect')
  seen.source = await t.exposure('source')
  await t.act('#inspect')
  await answer(t)
  seen.draft = await t.exposure('draft')
  await pending(t)
  seen.pending = await t.exposure('pending')
  await t.act('#lookup')
  await locked(t)
  seen.locked = await t.exposure('locked')
  await t.act('#deny')
  await t.act('#reveal')
  await locked(t)
  seen.denied = await t.exposure('denied')
  json(t.label + '-blind', seen)
  if (expected) assert.deepEqual(seen, expected, t.label + ' blind signals changed')
  await t.act('#deny')
  await reveal(t)
  const variant = t.record.variants?.T1
  const cell = variant === 'T.other' ? '4,2' : '3,3'
  const time = variant === 'T.late' ? '12:09' : '12:05'
  const noOrigin = { 'T.noOrder': /没有建造令/, 'T.gap': /原选择未知/, 'T.keep': /明确选择保留/ }[variant]
  assert.deepEqual(await mapCells(t, '原局指令'), noOrigin ? [] : [cell])
  await t.act(tool('text'))
  const list = await t.text('.fm-list')
  if (noOrigin) {
    await t.has(noOrigin)
    assert.doesNotMatch(list, /t\.order/)
  } else {
    assert(list.includes(time) && list.includes('t.order'), list)
    assert((await t.text('.desk')).includes('下令在 (' + cell + ')'))
  }
  await t.frame('authorized')
  return seen
}

async function sample(t) {
  await freeze(t)
  await t.frame('freeze')
  await answer(t)
  await t.act('#submit')
  await t.state('locked')
  await t.absent('#submit,#site-A,#next')
  await t.act('#reveal')
  await t.state('review')
  await t.act('#compare')
  await t.has(/95/, /91/)
  await t.frame('review')
  await t.act('#exit')
  await t.state('replay')
  await t.has(/12:04/)
  await t.absent('#site-A,#undo,#submit')
  await t.frame('return')
}

async function main() {
  console.log('EVIDENCE', out)
  const before = version()
  console.log(before)
  const args = ['--disable-gpu', '--disable-gpu-rasterization', '--num-raster-threads=1',
    '--disable-skia-runtime-opts', '--disable-lcd-text']
  browser = await chromium.launch({ executablePath: chrome, headless: true, args })
  try {
    const environment = { node: process.version, playwright, chrome: browser.version(), args, ...before, smoke }
    json('environment', environment)
    console.log(environment)
    if (smoke) await run('sample', wide, 'mouse', null, sample)
    else {
      const both = async t => { await first(t); await second(t) }
      for (const route of ['redo', 'cross']) await run(route, wide, 'mouse', null, revisit, markAnchor)
      await run('wide', wide, 'mouse', null, both)
      await run('keys', wide, 'keys', null, both)
      await run('narrow', narrow, 'touch', null, both)
      await run('gates', wide, 'mouse', null, permissions)
      let baseline, timeBaseline
      for (const [T1, T2] of [['base', 'base'], ['T.other', 'T.result'], ['T.noOrder', 'T.hidden'],
        ['T.gap', 'T.switch'], ['T.late', 'T.switchExact'], ['T.keep'], ['T.past']]) {
        await run(T1, wide, 'mouse', { T1, T2 }, async t => {
          const snapshot = await blindFirst(t, baseline)
          baseline ??= snapshot
          if (T2) {
            const snapshot2 = await blindSecond(t, timeBaseline)
            timeBaseline ??= snapshot2
          }
        })
      }
    }
    assert.deepEqual(errors, [])
    assert.deepEqual(version(), before, 'source changed during run')
    json('result', { ...environment, passed: evidence.map(r => r.label) })
    console.log('PASS', evidence.map(r => r.label).join(', '))
  } finally {
    await browser.close()
  }
}
main().catch(error => {
  console.error(error)
  process.exitCode = 1
})
