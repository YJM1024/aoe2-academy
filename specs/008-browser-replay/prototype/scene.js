/* 008 r1 · 15H / T021. Offline design sample. The viewer gets only projected
 * objects. The local fixture also carries the alternative views for auditing.
 * This is not an access-controlled distribution format. */
(() => {
  'use strict';
  // Shared brushes and individual swatches, compiled from field.svg (739253d59c744255).
  // Swatches are row-major; the first two characters identify terrain and height.
  const brushes = `<linearGradient id="sfld-earth" gradientUnits="userSpaceOnUse" x1="707" y1="24" x2="520" y2="579"><stop stop-color="#48594C"/><stop offset=".27" stop-color="#788358"/><stop offset=".63" stop-color="#697950"/><stop offset="1" stop-color="#334E47"/></linearGradient><radialGradient id="sfld-hay"><stop stop-color="#D2B887" stop-opacity=".73"/><stop offset=".54" stop-color="#C0B76B" stop-opacity=".44"/><stop offset="1" stop-color="#C5B86B" stop-opacity="0"/></radialGradient><radialGradient id="sfld-moss"><stop stop-color="#274737" stop-opacity=".78"/><stop offset=".6" stop-color="#395A47" stop-opacity=".57"/><stop offset="1" stop-color="#325647" stop-opacity="0"/></radialGradient><radialGradient id="sfld-shadow"><stop stop-color="#162D24" stop-opacity=".84"/><stop offset=".61" stop-color="#213F35" stop-opacity=".58"/><stop offset="1" stop-color="#173C32" stop-opacity="0"/></radialGradient><linearGradient id="sfld-green" x2=".24" y2="1"><stop stop-color="#C3BC66"/><stop offset=".36" stop-color="#929A50"/><stop offset="1" stop-color="#415D3B"/></linearGradient><linearGradient id="sfld-ochre" x2=".16" y2="1"><stop stop-color="#EBD180"/><stop offset=".4" stop-color="#C3A34F"/><stop offset="1" stop-color="#6D7235"/></linearGradient><g id="sfld-hatch"><path d="m0 6 9-1-4 1.5 10-1-3 1-7 1zm15-5 5-1-1 1-6 1zm2 8 6-2h4l-5 1.5zm17-5 2-1 4-.2-2 1zm-14 9 12-3-3 2 9-1-4 1.5zm15-5 6-.8-1 1zM1 13l8-1-2 1-7 1zm4 2 8-1-2 1z"/><path d="m9 3 2-1-.8 1zm15 1 4-1-2 1.2zm7 11 2-1-.5 1zM0 10l3-1-1 1zm7-7 2-.7-.2.8zM29 8l3-.7-1 1z"/></g><g id="sfld-fleck"><path d="m0 1 1.5-1-.2 1.4zm4 0 2-1-1 1.4zm9 4 1.5-1-1 1.4zm-7 2 2.3-.5L7 8zM1 9l1.3-1v1zm17-8 1.4-.4-.2.9zM9 3l1.5-.3-.3.9z"/></g><pattern id="sfld-thread" patternUnits="userSpaceOnUse" width="121" height="63"><g fill="#253B31" opacity=".38"><use href="#sfld-hatch" x="21" y="4"/><use href="#sfld-hatch" x="76" y="34"/><use href="#sfld-hatch" transform="translate(4 44) scale(1.36 .96)"/><use href="#sfld-fleck" x="64" y="4"/><use href="#sfld-fleck" x="30" y="23"/><use href="#sfld-fleck" x="1" y="18"/><use href="#sfld-fleck" x="69" y="47"/><use href="#sfld-fleck" x="54" y="35"/><use href="#sfld-fleck" x="101" y="11"/><path d="m54 29 12-2-4 1.6 8-.6-9 2zm44-20 9-2-4 1.7 9-.5-6 1.6zm-86 26 18-4-6 2 13-.5-9 1.5zM3 8l10-3-3 2 4 .4z"/></g><g fill="#ECE19C" opacity=".48"><use href="#sfld-hatch" x="18" y="3"/><use href="#sfld-hatch" x="73" y="33"/><use href="#sfld-hatch" transform="translate(1 43) scale(1.36 .96)"/><use href="#sfld-fleck" x="63" y="3"/><use href="#sfld-fleck" x="29" y="22"/><use href="#sfld-fleck" x="1" y="17"/><use href="#sfld-fleck" x="68" y="46"/><use href="#sfld-fleck" x="53" y="34"/><use href="#sfld-fleck" x="100" y="10"/><path d="m51 28 11-2-4 1.6 8-.6-9 2zm44-20 9-2-4 1.7 9-.5-6 1.6zm-86 26 18-4-6 2 13-.5-9 1.5zM1 7l10-3-3 2 4 .4z"/></g><g fill="#F2D87D" opacity=".68"><use href="#sfld-fleck" x="96" y="52"/><use href="#sfld-fleck" x="23" y="43"/><use href="#sfld-fleck" x="76" y="18"/><use href="#sfld-fleck" x="44" y="16"/><use href="#sfld-fleck" x="53" y="53"/></g></pattern><g id="sfld-scumble"><path d="M5 39 36 29 24 29 62 22 46 22 82 12 69 13 109 4 128 6 115 9 151 10 139 13 119 14 132 16 94 22 114 23 55 36 70 32 29 43 41 38Z" opacity=".35"/><path d="m0 40 32-10-5 3 19-3-24 7 5-3zm33-14 33-9-10 5 21-4-26 7 5-3zm62-17 30-9-13 5 22-2-20 5 4-2zm-2 21 44-12-27 9 3-2zm-28 5 8-1-31 8 8-4-11 2zm66-21 29-6-5 3z" opacity=".64"/></g><pattern id="sfld-meadow" patternUnits="userSpaceOnUse" width="1120" height="600"><path fill="url(#sfld-earth)" d="M0 0H1120V600H0Z"/><g fill="url(#sfld-moss)"><ellipse cx="144" cy="228" rx="133" ry="91"/><ellipse cx="436" cy="75" rx="131" ry="65"/><ellipse cx="332" cy="144" rx="154" ry="58"/><ellipse cx="567" cy="235" rx="118" ry="82"/><ellipse cx="305" cy="259" rx="87" ry="59"/><ellipse cx="444" cy="369" rx="162" ry="88"/><ellipse cx="805" cy="405" rx="238" ry="76"/><ellipse cx="1003" cy="351" rx="126" ry="96"/><ellipse cx="688" cy="534" rx="148" ry="54"/></g><g fill="url(#sfld-hay)"><ellipse cx="344" cy="198" rx="209" ry="93"/><ellipse cx="480" cy="137" rx="121" ry="65"/><ellipse cx="234" cy="285" rx="170" ry="52"/><ellipse cx="399" cy="279" rx="160" ry="50"/><ellipse cx="660" cy="163" rx="96" ry="69"/><ellipse cx="890" cy="334" rx="126" ry="75"/><ellipse cx="820" cy="390" rx="98" ry="42"/><ellipse cx="673" cy="446" rx="128" ry="62"/><ellipse cx="740" cy="477" rx="78" ry="32"/></g><g fill="#2A493C" opacity=".43"><use href="#sfld-scumble" transform="translate(81 240) rotate(-2)"/><use href="#sfld-scumble" transform="translate(130 216) rotate(-10) scale(1.55 .7)"/><use href="#sfld-scumble" transform="translate(273 184) rotate(11) scale(1.5 .66)"/><use href="#sfld-scumble" transform="translate(158 262) rotate(-7) scale(1.3 .62)"/><use href="#sfld-scumble" transform="translate(280 296) rotate(3)"/><use href="#sfld-scumble" transform="translate(437 125) rotate(-1) scale(1.55 .85)"/><use href="#sfld-scumble" transform="translate(352 117) rotate(-8)"/><use href="#sfld-scumble" transform="translate(392 261) rotate(-6) scale(1.2 .67)"/><use href="#sfld-scumble" transform="translate(558 155) rotate(3) scale(.96 .74)"/><use href="#sfld-scumble" transform="translate(885 364) rotate(-4)"/><use href="#sfld-scumble" transform="translate(694 432) rotate(-9) scale(1.5 .94)"/><use href="#sfld-scumble" transform="translate(632 508) rotate(-7)"/><use href="#sfld-scumble" transform="translate(712 351) scale(1.36 .86)"/></g><g fill="#DBCE76" opacity=".46"><use href="#sfld-scumble" transform="translate(99 236) rotate(-8) scale(1.62 .9)"/><use href="#sfld-scumble" transform="translate(244 161) rotate(-5) scale(1.45 1)"/><use href="#sfld-scumble" transform="translate(426 92) scale(1.03 .8)"/><use href="#sfld-scumble" transform="translate(189 266) scale(1.4 1.2)"/><use href="#sfld-scumble" transform="translate(299 265) rotate(-5) scale(1.56 .8)"/><use href="#sfld-scumble" transform="translate(373 187) rotate(9) scale(1.28 .47)"/><use href="#sfld-scumble" transform="translate(572 151) rotate(-3) scale(.72 .72)"/><use href="#sfld-scumble" transform="translate(822 306) rotate(-5) scale(1.02 .93)"/><use href="#sfld-scumble" transform="translate(712 388) rotate(-4) scale(1.48 .9)"/><use href="#sfld-scumble" transform="translate(617 429) scale(1.38 1.02)"/></g><path fill="url(#sfld-thread)" opacity=".78" d="M0 0H1120V600H0Z"/></pattern><linearGradient id="sfld-stone" x2=".3" y2="1"><stop stop-color="#BCBB97"/><stop offset=".42" stop-color="#868D7B"/><stop offset="1" stop-color="#434D43"/></linearGradient><g id="sfld-chip"><ellipse cx="2" cy="1.5" rx="8" ry="2.6" fill="url(#sfld-shadow)"/><path d="M-5 0-3-3 1-4 4-2 5 0 1 2-4 1Z" fill="#4A554C"/><path d="M-5 0-3-3 1-4 2 0-2 1Z" fill="#9F9F87"/><path d="M-4-2-3-3 1-4 3-3 0-2Z" fill="#D5C89F"/><path d="M2 0 4-2 5 0 1 2Z" fill="#616A5C"/></g><g id="sfld-boulder"><ellipse cx="5" cy="2" rx="19" ry="6" fill="url(#sfld-shadow)"/><path d="M-13 0-11-5-6-10 2-13 7-12 12-6 14 0 7 3-2 4-11 2Z" fill="#3C514A"/><path d="M-12 0-10-5-6-10 2-13 7-12 3-7 0 2-8 2Z" fill="url(#sfld-stone)"/><path d="M-9-6-6-10 2-13 7-12 3-9-2-9-4-7Z" fill="#C6C29E"/><path d="M-6-10 2-13 7-12 3-12-1-11-3-9Z" fill="#EEE1B4"/><path d="M4-8 7-12 12-6 11-2 8 0 1 1Z" fill="#586960"/><path d="m3-7 4-5-1 5L2-2ZM-9 0l5-7 2-1-2 4 3-1-4 2-1 2Z" fill="#ACAE90"/><path d="M0 1 2-2 5-3 3 0 9-1 7 1 2 2ZM-13 0l3-4 3-1-1 3 3 1-5 1Z" fill="#74813D"/><path d="m-10-4 3-1-1 1-3 1zm12 2 3-1-1 1zM-6-9l2-1-1 2z" fill="#D2C262"/></g><g id="sfld-crag"><ellipse cx="4" cy="1" rx="31" ry="8" fill="url(#sfld-shadow)"/><use href="#sfld-boulder" transform="translate(-7 -4) scale(.84 .85)"/><use href="#sfld-boulder" transform="translate(8 0) scale(.95 1.25)"/><use href="#sfld-chip" x="-7" y="3"/><use href="#sfld-chip" transform="translate(22 2) scale(.64)"/></g><g id="sfld-sprig"><path d="M-6 0Q-1-2 7-1L5 0 10 1 0 2Z" fill="#304A32" opacity=".63"/><path d="M-3 0-7-4-3-3-4-7-1-3 1-9 2-3 6-6 4-2 8-3 4 0Z" fill="#486038"/><path d="M-4 0-8-5Q-4-4-2-1L-5-8Q-1-6 0-2L1-8 2-3 7-7 3-1 1 0Z" fill="url(#sfld-green)"/><path d="m-8-5 4 2-1 .6zm3-3 3 2 1 2zm6 0 1 1-1 3zm6 1-2 3H4Z" fill="#E1CB73"/></g><g id="sfld-fan"><ellipse cx="3" cy=".5" rx="19" ry="4.7" fill="url(#sfld-shadow)"/><path d="M-11 0-15-5-10-3-11-7-5-4-7-13-3-6-2-11 1-7 4-13 4-8 10-11 6-5 14-7 10-2 18-3 9 1 1 2Z" fill="#304F33"/><path d="M-8 0Q-12-5-16-6L-10-5-5-1-9-9-5-7-2-2-4-12Q-1-9 0-4L2-14 4-11 3-4Q8-11 11-11L6-3 15-8 8-1 16-4 12 0Z" fill="url(#sfld-green)"/><path d="M-13-5-16-6-11-6-7-3ZM-9-9-5-7-3-4ZM-4-12-1-9 0-5ZM2-14 3-11 2-7ZM11-11 8-7 6-7ZM15-8 11-4 10-5Z" fill="#D1C864"/><use href="#sfld-sprig" transform="translate(-4 2) scale(.83 .9)"/><use href="#sfld-sprig" transform="translate(6 3) scale(.76 .66)"/></g><g id="sfld-bloom"><use href="#sfld-sprig" x="1" y="1"/><path d="M-2 0-6-9M0 0 1-11M3 0 6-6" fill="none" stroke="#556936" stroke-width=".9"/><path d="m-8-9 1-2 2 1 1-1-.5 3H-7Zm7-2 1-2 2 1 1-.8-.5 2.8-2 1ZM4-6l2-2 2 1-1 2H5Z" fill="#F8D369"/><path d="m-8-9 1-2 1 1zm7-2 1-2 1 1zm5 5 2-2 1 1z" fill="#FFF3BA"/></g><g id="sfld-briar"><ellipse cx="4" cy="1" rx="25" ry="7.5" fill="url(#sfld-shadow)"/><path d="m-19-3 4-5 5-2 2-4 5 1 4-4 6 2 1 3 6 1 2 5 4 2-2 5-5 1-2 2H1l-4-2-6 1-3-3-6-1Z" fill="#284B36"/><path d="m-19-3 3-5 6-2 2-4 5 1 4-4 6 2-2 2 3 2-1 4 4-3 4 1 1 4-6 1 3 1-6 2-4 3-4-5-5 2-3-1-5 2Z" fill="#43633B"/><path d="m-19-3 3-5 5-2 2-4 6 1 4-4 6 2-3 4-5-1 3 2-5 1-4 3-2-2-3 1-1 2Zm15 1 2-5 4-1 2-2 3 2-2 3-4 1ZM9-7l4-4 3 2-2 2Z" fill="#708746"/><path d="m-17-6 1-2 5-1-2 2zm6-4 2-4 4 1-1 3zm7-2 5-5 5 1-3 3zm2 6 3-2 2 1-4 3Zm13-3 2-2 3 1-3 2Z" fill="#A9AF52"/><path d="m-13-8 1-2 2 1zm5-5 2-1 1 1-3 1zm7-2 2-2 2 1-3 2zm5 4 2-1 .5 1H5ZM0-6l2-2 1 2Z" fill="#DFCE72"/><use href="#sfld-sprig" transform="translate(-8 3) scale(.76)"/><use href="#sfld-fleck" x="-9" y="-8" fill="#96A54C"/></g><g id="sfld-fringe"><use href="#sfld-briar" transform="translate(-11 -1) scale(.68)"/><use href="#sfld-briar" transform="translate(3 1) scale(.95 1.12)"/><use href="#sfld-fan" transform="translate(17 3) scale(.6)"/><use href="#sfld-chip" x="-8" y="5"/></g><g id="sfld-herbs"><use href="#sfld-sprig" transform="translate(10 -3) scale(.76)"/><use href="#sfld-bloom" x="-1" y="-2"/><use href="#sfld-sprig" x="-11" y="3"/><use href="#sfld-bloom" transform="translate(5 6) scale(.78)"/></g><linearGradient id="sfld-tide" gradientUnits="userSpaceOnUse" x1="768" y1="192" x2="601.6" y2="524.8"><stop stop-color="#24444B"/><stop offset=".13" stop-color="#2F6266"/><stop offset=".25" stop-color="#538C85"/><stop offset=".3125" stop-color="#ADBA8D"/><stop offset=".42" stop-color="#D2B887"/><stop offset=".545" stop-color="#C5B686"/><stop offset=".625" stop-color="#578F86"/><stop offset=".73" stop-color="#316E6C"/><stop offset=".86" stop-color="#28565B"/><stop offset="1" stop-color="#24444B"/></linearGradient><g id="sfld-glint"><path d="m-23 0 18-2 6 .8 17-.3-20 2-5-.6zm21 3 11-1 5 .6-9 .7zm17-5 9-.7-4 .9z" fill="#ABE3D5" opacity=".55"/><path d="m-13-1 7-.9 4 .6-8 .7zm20 0 9-.5-6 .8zM2 2l7-.4.6.6-6 .3z" fill="#E5F7CD"/></g><g id="sfld-wash"><path d="M0 9 12 6 35 7 49 5 81 5 83 7 55 7 54 9 65 10 45 10 17 13 25 10ZM20 1 40 0 54 2 39 3ZM58 14 76 12 92 14 77 14 76 16Z"/></g><pattern id="sfld-current" patternUnits="userSpaceOnUse" width="191" height="107"><g fill="#24444B" opacity=".39"><use href="#sfld-wash" x="3" y="4"/><use href="#sfld-wash" x="72" y="40"/><use href="#sfld-wash" x="8" y="73"/><use href="#sfld-wash" transform="translate(121 21) scale(.72 .68)"/><use href="#sfld-hatch" x="12" y="25"/><use href="#sfld-hatch" x="111" y="15"/><use href="#sfld-hatch" x="135" y="77"/><use href="#sfld-hatch" x="67" y="89"/></g><g fill="#C7F1DA" opacity=".35"><use href="#sfld-wash" x="93" y="2"/><use href="#sfld-wash" x="12" y="31"/><use href="#sfld-wash" x="86" y="65"/><use href="#sfld-wash" transform="translate(1 60) scale(.6 .41)"/><use href="#sfld-hatch" x="60" y="14"/><use href="#sfld-hatch" x="132" y="35"/><use href="#sfld-hatch" x="26" y="77"/><use href="#sfld-hatch" x="103" y="88"/></g><path fill="#D3F4CD" opacity=".77" d="m10 29 33-3 11 1-17 1-5-.5zm86-9 23-1-4 1-6-.3zm16 20 20-2-2 1zm10 19 46-1-16 1-11-.4zm-54 8 10-1-2 1zm-53 5 19-2-3 1.8zm29 22 25-2-6 1.6-14-.3zm64-8 49-2-6 1.3-15-.6zm43 12 19-1-5 1z"/></pattern><pattern id="sfld-stream" patternUnits="userSpaceOnUse" width="1120" height="600"><path d="M0 0H1120V600H0Z" fill="url(#sfld-tide)"/><path d="M0 0H1120V600H0Z" fill="url(#sfld-current)" opacity=".66"/></pattern><g id="sfld-bar"><path d="M-32 1-16-2-20-3-4-4 6-8 22-7 14-4 24-4 13-2 32-2 19 1 24 2 2 5 14 6-13 7-6 4-24 4-16 2Z" fill="#BE9959" opacity=".45"/><path d="M-22 1-13-1 4-2-6-3 8-6 15-6 11-3 22-4 9-1 17 0-6 2 6 3-11 5-9 3-23 3-13 1Z" fill="#F0D38B" opacity=".63"/><use href="#sfld-hatch" x="-19" y="-9" fill="#885F33" opacity=".55"/><use href="#sfld-hatch" x="-20" y="-10" fill="#FFF3BB" opacity=".72"/></g><g id="sfld-lip"><path d="M-52 0 0-26 6-22-1-19 5-18-6-11-19-13-18-8-30-4-27 0-42 3Z" fill="#60867A" opacity=".62"/><path d="M-52 0 0-26 3-24-9-20-2-19-15-15-15-14-21-15-26-10-32-9-30-6-45 2Z" fill="#C9B67E" opacity=".73"/><path d="M-52 0 0-26 1-25-18-18-16-17-25-15-25-13-39-7-36-6-47 1Z" fill="#515637"/><path d="M-44 3-39 2-28 0-36-1-26-4-31-1-22 0-32 2-41 4ZM-27-7-19-8-18-10-11-12-16-10-16-7ZM-11-14 1-17-2-16Z" fill="#D2EAC7" opacity=".86"/><path d="M-42 2-38 0-34 1-38 2ZM-25-6-23-9-19-8-18-6ZM-14-14-10-16-7-15-10-13Z" fill="#4E6251"/><path d="M-41 1-38 0-36 1ZM-25-7-23-9-20-8ZM-13-14-10-16-8-15Z" fill="#D5CA95"/></g><g id="sfld-bank"><path d="M-52 0 0-26 2-24-10-17-7-16-20-11-26-10-24-4-32 0-37 5Z" fill="#2A483E" opacity=".65"/><path d="M-52 0 0-26 1-25-13-20-10-18-21-16-28-9-36-8-34-5-45 2Z" fill="#9B8D56"/><path d="M-52 0 0-26-10-22-32-12-29-12-44-5-41-4Z" fill="#48594C"/><path d="M-37 4-30 0-26-1-29-3-20-5-24-4-23-1-32 2ZM-23-9-16-12-18-10-8-12-12-10ZM-10-15-2-17-1-16Z" fill="#BFD5AE"/></g><g id="sfld-islet"><ellipse cx="3" cy="0" rx="18" ry="4" fill="#294747" opacity=".5"/><use href="#sfld-chip" transform="translate(-6 1) scale(.7 .6)"/><use href="#sfld-boulder" transform="translate(4 -2) scale(.55 .36)"/><path d="M-18 1-11 0-8 2 2 1-7 3-13 1ZM1 3 20 1 16 3Z" fill="#DBF0CC"/></g><g id="sfld-shingle"><path d="M-52 0 0-26 7-22-6-17 9-15-1-10-19-9-23-5-19-3-28-2-30 4-44 4Z" fill="#314B3E" opacity=".55"/><path d="M-52 0 0-26-1-22-15-16-6-15-8-13-24-10-29-5-38-3-34-1-42 3Z" fill="#717340"/><path d="M-51 0-10-21-12-20-17-17-23-15-32-11-34-8-39-6-45-2Z" fill="#48594C"/><path d="M-40 5-25 1-21 2-14 1-21 4-27 3ZM-18-8-11-8-13-7ZM-10-9 5-12 1-14 12-16 6-14 9-12 2-10Z" fill="#A1C4A4"/><use href="#sfld-islet" transform="translate(-22 -3) scale(.83)"/><use href="#sfld-chip" transform="translate(-9 -10) scale(.71)"/><use href="#sfld-sprig" transform="translate(-14 -14) scale(.54)"/></g><g id="sfld-dune"><path d="M-52 0 0-26 8-21-8-15 2-15-5-8-25-5-13-1-27 1-31 7-42 4Z" fill="#E0C78F" opacity=".7"/><path d="M-52 0 0-26 3-24-3-21-20-17-19-15-9-14-18-11-23-12-30-5-29-2-40 0-36 6Z" fill="#9D9857" opacity=".82"/><path d="M-52 0 0-26-5-22-16-20-23-16-27-11-34-10-32-7-47 2Z" fill="#697542"/><path d="M-40 4-21 0-25-2-14-3-18-2-15 0-24 2ZM-9-10 5-14-2-11Z" fill="#F6E2AD"/><use href="#sfld-chip" transform="translate(-27 -3) scale(.69)"/><use href="#sfld-fleck" x="-20" y="-17" fill="#825E3D"/></g><g id="sfld-sedge"><ellipse cx="5" cy="3" rx="24" ry="6" fill="url(#sfld-shadow)"/><path d="M-14 0-18-8-10-3-14-18-8-8-5-24-3-11 1-21 3-7 8-18 8-9 16-15 11-5 19-8 16-1 5 3Z" fill="#355335"/><path d="M-12 0Q-17-13-20-14L-12-9-8-3-13-20-8-12-6-6-6-22-2-5 0-26 2-7 8-21 5-5 12-15 8-4 19-12 12-3 19-5 13 0Z" fill="url(#sfld-ochre)"/><path d="M-12 1-18-6-8-2-12-16-6-7-3-2-5-14 1-5 4-17 4-3 11-13 8-3 18-9 11 1Z" fill="url(#sfld-green)"/><path d="M-10-4-14-21M-6-4-5-25M-1-6 2-20M5-2 11-23M10-3 17-15" fill="none" stroke="#E1BE6E" stroke-width="1.1"/><path d="m-15-21-1-6 2-1 1 7zm9-3-1-7 2-.3 1 7zm7 5 1-7 2 1-1 6zm9-3 1-5 3-2-2 7zm6 6 3-6 1 2-2 5z" fill="#75492A"/><path d="m-15-21-2-7 1-2 1 3zm9-3-1-8 1-2 1 6zm7 5 1-8 2-2-1 5zm9-3 1-6 3-3-2 5zm6 6 2-6 3-2-3 6z" fill="#EAC67A"/><path d="m-14 0-4-9 8 7-2-8 7 9-1-12 5 11 3-9 1 10 6-8-3 8 11-6-6 7 5-2-3 3H-8Z" fill="url(#sfld-ochre)"/><path d="m-16-7 5 3-1 1zm4-3 4 3 1 3zm6-3 2 2 1 6zm8 2 1 2-2 4zm7 2-2 5-2 .6zm8 2-3 4-3 .2z" fill="#F2CE76"/></g><g id="sfld-bed"><ellipse rx="40" ry="11" fill="url(#sfld-moss)"/><path d="M-37 1-24-3-14-2-21-5-9-7 26-5 23-2 36 0 23 4 29 5-9 9-8 6-30 6-20 4Z" fill="#324D38" opacity=".72"/><path d="M-28 4-9 3 0 4 18 2 25 4 13 6 20 7 0 9-3 7-17 6Z" fill="#806D39"/><path d="M-26 5-10 3-17 6ZM-14 8 3 5 13 6-1 7-4 9ZM8 9 22 5 17 8Z" fill="#C2AF60"/></g><g id="sfld-rush"><use href="#sfld-bed"/><use href="#sfld-sedge" transform="translate(-18 3) scale(.58 .48)"/><use href="#sfld-sedge" transform="translate(1 6) scale(.98 .84)"/><use href="#sfld-fan" transform="translate(19 0) scale(.8 .72)"/><use href="#sfld-sprig" transform="translate(-11 10) scale(1.24 1.2)"/><use href="#sfld-fan" transform="translate(9 11) scale(.66 .64)"/></g><g id="sfld-bog"><use href="#sfld-bed"/><use href="#sfld-fan" x="-16" y="-1"/><use href="#sfld-sedge" transform="translate(-5 6) scale(.93 .76)"/><use href="#sfld-sedge" transform="translate(16 3) scale(.69 .56)"/><use href="#sfld-fan" transform="translate(3 9) scale(.84 .96)"/><use href="#sfld-chip" x="-13" y="9"/></g><g id="sfld-drift"><use href="#sfld-bed" transform="translate(-3 3)"/><use href="#sfld-sedge" transform="translate(17 1) scale(.6 .51)"/><use href="#sfld-sedge" transform="translate(4 6) scale(.87 .81)"/><use href="#sfld-sedge" transform="translate(-11 10) scale(.73 .71)"/><use href="#sfld-fan" transform="translate(-26 6) scale(.57 .67)"/><use href="#sfld-fan" transform="translate(7 12) scale(.5)"/><use href="#sfld-sprig" transform="translate(-9 16) scale(.63)"/></g><g id="sfld-cane"><use href="#sfld-bed" transform="translate(4 3) scale(.85 .89)"/><use href="#sfld-sedge" transform="translate(-16 7) scale(.6 .52)"/><use href="#sfld-sedge" transform="translate(10 9) scale(.54 .9)"/><use href="#sfld-fan" transform="translate(19 3) scale(.83 .61)"/><use href="#sfld-chip" transform="translate(-3 8) scale(1.1)"/><use href="#sfld-sprig" transform="translate(3 13) scale(.89)"/></g><g id="sfld-escarpment"><path d="M0 26 52 0V12L0 38Z" fill="#484736" stroke="#494B38" stroke-width=".84"/><path d="M0 28 9 24 23 19 37 11 52 5V8L45 11 43 14 32 17 26 22 20 23 2 34 0 33Z" fill="#776C4F"/><path d="m0 34 9-5-1 3-8 5zm11-4 2-3 8-3-1 2zm12-9 6-2-2 3-8 4zm10-3 4-3 4-1-2 3-6 2zm10-6 9-5v3l-9 4z" fill="#948261"/><path d="M0 26 52 0V5L47 5 36 14 33 13 27 18 21 19 13 23 12 26 4 28 0 31Z" fill="#39422E"/><path d="M0 26 52 0V3L42 6 41 9 36 9 35 12 30 12 29 15 21 16 18 20 15 19 9 24 4 25 0 29Z" fill="#87914B"/><path d="M0 26 6 23 4 25ZM10 22 17 17.5 15 20ZM20 16 32 10 27 14ZM40 6 52 0 46 4Z" fill="#ECD578"/></g><g id="sfld-east"><use href="#sfld-escarpment"/><path d="M0 26 52 0V12L0 38Z" fill="#132D33" opacity=".47"/></g><g id="sfld-south"><use href="#sfld-escarpment" transform="scale(-1 1)"/></g><g id="sfld-section"><path d="M0 26 52 0V12L0 38Z" fill="#2D342D" stroke="#323931" stroke-width=".8"/><path d="M0 30 52 4V9L38 14 32 19 24 20 11 29 4 30 0 34Z" fill="#514938"/><path d="M0 26 52 0V4L43 7 39 11 35 10 33 13 22 17 13 24 10 24 0 29Z" fill="#667044"/><path d="m0 26 13-6-6 4zm16-7 7-5-3 3zm11-6 4-3 8-3-5 3zm16-8 9-5v1z" fill="#9FA058"/><path d="m2 35 6-4-1 2zm14-8 18-9-5 4zm17-7 9-5-5 4zm9-8 5-3 2 1z" fill="#64604A"/></g><g id="sfld-right"><use href="#sfld-section"/><path d="M0 26 52 0V12L0 38Z" fill="#091E27" opacity=".5"/></g><g id="sfld-left"><use href="#sfld-section" transform="scale(-1 1)"/></g><g id="sfld-outlet"><path d="M-52 0 0 26V38L-52 12Z" fill="#19343D" stroke="#19343D" stroke-width=".8"/><path d="M-52 0 0 26V30L-52 4Z" fill="#2F5352"/><path d="M-52 0-40 6-41 7ZM-36 8-24 14-29 13ZM-20 16-13 19.5-16 19ZM-8 22 0 26V27Z" fill="#648E79"/></g><clipPath id="sfld-limit"><path d="M0-26 52 0 0 26-52 0Z"/></clipPath>`;
  const swatches = [
    `.0<path d="M456 36l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(456 62)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fringe" transform="translate(-3 4) scale(.94 .98)"/><use href="#sfld-sprig" transform="translate(24 3) scale(.7)"/><use href="#sfld-sprig" transform="translate(-21 8) scale(.6)"/></g></g>`,
    `.0<path d="M508 62l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(508 88)"><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(-22 1) scale(.67)"/><use href="#sfld-chip" transform="translate(2 8) scale(.7)"/><use href="#sfld-briar" transform="translate(7 -4) scale(.68)"/><use href="#sfld-fan" transform="translate(25 3) scale(.56)"/></g></g>`,
    `.0<path d="M560 88l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(560 114)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-31 -3) scale(.51)"/><use href="#sfld-herbs" transform="translate(12 4) scale(.83)"/><use href="#sfld-fan" transform="translate(-7 -6) scale(.48)"/></g></g>`,
    `.0<path d="M612 114l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(612 140)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-22 5) scale(.7)"/><use href="#sfld-crag" transform="translate(0 0) scale(.91 1.02)"/><use href="#sfld-sprig" transform="translate(8 8) scale(1.03)"/><use href="#sfld-fan" transform="translate(21 4) scale(.57)"/></g></g>`,
    `.0<path d="M664 140l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(664 166)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(-11 3) scale(.84)"/><use href="#sfld-herbs" transform="translate(18 3) scale(.54)"/><use href="#sfld-sprig" transform="translate(-24 -3) scale(.7)"/></g></g>`,
    `r0<path d="M716 166l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(716 192)"><g clip-path="url(#sfld-limit)"><use href="#sfld-cane" transform="translate(3 2) scale(.94)"/><use href="#sfld-sedge" transform="translate(25 3) scale(.48 .42)"/><use href="#sfld-sprig" transform="translate(-29 3) scale(.73)"/><use href="#sfld-bloom" transform="translate(1 16) scale(.64)"/></g></g>`,
    `~0<path d="M768 192l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(768 218)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-shingle"/></g><use href="#sfld-glint" transform="translate(8 -10) scale(.51)"/><use href="#sfld-glint" transform="translate(13 5) scale(.93)"/><use href="#sfld-glint" transform="translate(-9 14) scale(.42)"/></g></g>`,
    `~0<path d="M820 218l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(820 244)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-bank" transform="scale(-1 -1)"/></g><use href="#sfld-glint" transform="translate(-11 -1) scale(.83)"/><use href="#sfld-glint" transform="translate(12 -7) scale(.52)"/><use href="#sfld-glint" transform="translate(-8 12) scale(.5)"/></g></g>`,
    `r0<path d="M872 244l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(872 270)"><g clip-path="url(#sfld-limit)"><use href="#sfld-drift" transform="translate(-3 0) scale(1.03 1.06)"/><use href="#sfld-sprig" transform="translate(27 1) scale(.76)"/><use href="#sfld-chip" transform="translate(2 15) scale(.51)"/></g></g>`,
    `.0<path d="M924 270l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(924 296)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fringe" transform="translate(11 1) scale(.75 .85)"/><use href="#sfld-sprig" transform="translate(-14 5) scale(.87)"/><use href="#sfld-fan" transform="translate(-6 -5) scale(.69)"/><use href="#sfld-sprig" transform="translate(4 14) scale(.72)"/></g></g>`,
    `.0<path d="M976 296l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(976 322)"><g clip-path="url(#sfld-limit)"><use href="#sfld-crag" transform="translate(-3 4) scale(.89 1.23)"/><use href="#sfld-fan" transform="translate(23 3) scale(.76)"/><use href="#sfld-sprig" transform="translate(11 9) scale(.73)"/><use href="#sfld-chip" transform="translate(-4 14) scale(.62)"/></g></g>`,
    `.0<path d="M1028 322l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(1028 348)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-briar" transform="translate(18 2) scale(.82)"/><use href="#sfld-briar" transform="translate(-3 2) scale(1.14 1.26)"/><use href="#sfld-fan" transform="translate(-21 2) scale(.63)"/><use href="#sfld-boulder" transform="translate(5 10) scale(.81 .66)"/><use href="#sfld-sprig" transform="translate(-6 13) scale(.72)"/></g></g>`,
    `.0<path d="M404 62l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(404 88)"><g clip-path="url(#sfld-limit)"><use href="#sfld-boulder" transform="translate(10 -2) scale(.9)"/><use href="#sfld-fan" transform="translate(23 1) scale(.65)"/><use href="#sfld-chip" transform="translate(-2 6) scale(.6)"/><use href="#sfld-sprig" transform="translate(-13 -1) scale(1.15)"/><use href="#sfld-bloom" transform="translate(-22 6) scale(.69)"/></g></g>`,
    `.1<path d="M456 76l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(456 102)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(-22 0) scale(.64)"/><use href="#sfld-sprig" transform="translate(20 -2) scale(.54)"/><use href="#sfld-sprig" transform="translate(-9 12) scale(.64)"/></g></g>`,
    `r1<path d="M508 102l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(508 128)"><g data-edge="x"><use href="#sfld-east"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-bog" transform="translate(0 0) scale(.94)"/><use href="#sfld-sprig" transform="translate(29 -1) scale(.71)"/><use href="#sfld-bloom" transform="translate(4 16) scale(.65)"/></g></g>`,
    `.0<path d="M560 140l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(560 166)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bloom" transform="translate(20 3) scale(.64)"/><use href="#sfld-chip" transform="translate(-3 6) scale(.64)"/><use href="#sfld-sprig" transform="translate(-23 6) scale(.55)"/><use href="#sfld-sprig" transform="translate(7 -9) scale(.7)"/></g></g>`,
    `.0<path d="M612 166l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(612 192)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-23 4) scale(.85)"/><use href="#sfld-herbs" transform="translate(0 -1) scale(.7)"/><use href="#sfld-chip" transform="translate(18 2) scale(.44)"/><use href="#sfld-fan" transform="translate(9 12) scale(.64)"/></g></g>`,
    `r0<path d="M664 192l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(664 218)"><g clip-path="url(#sfld-limit)"><use href="#sfld-drift" transform="translate(4 0) scale(1 1)"/><use href="#sfld-sedge" transform="translate(29 2) scale(.44 .34)"/><use href="#sfld-sprig" transform="translate(7 15) scale(.82)"/></g></g>`,
    `~0<path d="M716 218l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(716 244)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-lip"/></g><use href="#sfld-glint" transform="translate(13 0) scale(.74)"/><use href="#sfld-glint" transform="translate(-5 -9) scale(.49)"/><use href="#sfld-islet" transform="translate(-11 7) scale(.8)"/></g></g>`,
    `~0<path d="M768 244l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(768 270)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-shingle" transform="scale(-1 -1)"/></g><use href="#sfld-glint" transform="translate(-6 3) scale(.91)"/><use href="#sfld-glint" transform="translate(17 -7) scale(.62)"/><use href="#sfld-glint" transform="translate(-22 -6) scale(.44)"/></g></g>`,
    `r0<path d="M820 270l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(820 296)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bog" transform="translate(-9 0) scale(.79 .82)"/><use href="#sfld-sedge" transform="translate(20 -1) scale(.6 .4)"/><use href="#sfld-sprig" transform="translate(25 3) scale(.75)"/><use href="#sfld-bloom" transform="translate(10 12) scale(.71)"/></g></g>`,
    `.0<path d="M872 296l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(872 322)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(7 -1) scale(.79)"/><use href="#sfld-sprig" transform="translate(-14 12) scale(.5)"/><use href="#sfld-herbs" transform="translate(21 3) scale(.53)"/></g></g>`,
    `.0<path d="M924 322l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(924 348)"><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(-9 -7) scale(.64)"/><use href="#sfld-sprig" transform="translate(19 -1) scale(.79)"/><use href="#sfld-fan" transform="translate(3 10) scale(.76)"/><use href="#sfld-bloom" transform="translate(-14 6) scale(.87)"/></g></g>`,
    `.0<path d="M976 348l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(976 374)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-fringe" transform="translate(10 3) scale(.89 1.08)"/><use href="#sfld-sprig" transform="translate(-23 3) scale(.81)"/><use href="#sfld-fan" transform="translate(-3 9) scale(.8)"/></g></g>`,
    `.0<path d="M352 88l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(352 114)"><g clip-path="url(#sfld-limit)"><use href="#sfld-briar" transform="translate(23 2) scale(.72)"/><use href="#sfld-fringe" transform="translate(-10 5) scale(.79 1.05)"/><use href="#sfld-bloom" transform="translate(-30 5) scale(.66)"/><use href="#sfld-sprig" transform="translate(8 13) scale(.6)"/></g></g>`,
    `.1<path d="M404 102l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(404 128)"><g data-edge="y"><use href="#sfld-south"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(-18 -5) scale(.5)"/><use href="#sfld-herbs" transform="translate(-23 5) scale(.51)"/><use href="#sfld-sprig" transform="translate(16 6) scale(.72)"/><use href="#sfld-fan" transform="translate(-6 10) scale(.64)"/></g></g>`,
    `.1<path d="M456 128l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(456 154)"><g data-edge="x"><use href="#sfld-east"/></g><g data-edge="y"><use href="#sfld-south"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-22 0) scale(.51)"/><use href="#sfld-chip" transform="translate(15 10) scale(.38)"/></g></g>`,
    `.0<path d="M508 166l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(508 192)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-20 -3) scale(.7)"/><use href="#sfld-chip" transform="translate(-7 -9) scale(.42)"/><use href="#sfld-bloom" transform="translate(20 6) scale(.61)"/></g></g>`,
    `.0<path d="M560 192l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(560 218)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(4 -3) scale(.72)"/><use href="#sfld-sprig" transform="translate(-10 6) scale(.77)"/><use href="#sfld-sprig" transform="translate(22 3) scale(.82)"/></g></g>`,
    `r0<path d="M612 218l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(612 244)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sedge" transform="translate(26 2) scale(.59 .4)"/><use href="#sfld-rush" transform="translate(6 2) scale(.74 .71)"/><use href="#sfld-chip" transform="translate(-20 4) scale(.77)"/><use href="#sfld-sprig" transform="translate(8 14) scale(.86)"/></g></g>`,
    `=0<path d="M664 244l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(664 270)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-dune"/></g><use href="#sfld-bar" transform="translate(10 0) scale(.86)"/><use href="#sfld-islet" transform="translate(-18 6) scale(.8)"/><use href="#sfld-glint" transform="translate(7 12) scale(.62)"/></g></g>`,
    `=0<path d="M716 270l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(716 296)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-dune" transform="scale(-1 -1)"/></g><use href="#sfld-glint" transform="translate(-9 -9) scale(.73)"/><use href="#sfld-bar" transform="translate(-11 1) scale(.9)"/><use href="#sfld-glint" transform="translate(10 6) scale(.59)"/><use href="#sfld-islet" transform="translate(19 -4) scale(.74)"/></g></g>`,
    `.0<path d="M768 296l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(768 322)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-23 5) scale(.78)"/><use href="#sfld-fan" transform="translate(4 8) scale(.72)"/><use href="#sfld-chip" transform="translate(-8 11) scale(.56)"/></g></g>`,
    `.0<path d="M820 322l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(820 348)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-20 7) scale(.72)"/><use href="#sfld-chip" transform="translate(20 1) scale(.52)"/></g></g>`,
    `.0<path d="M872 348l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(872 374)"><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(-8 2) scale(.64)"/><use href="#sfld-sprig" transform="translate(18 3) scale(.85)"/><use href="#sfld-chip" transform="translate(-24 4) scale(.58)"/></g></g>`,
    `.0<path d="M924 374l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(924 400)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-1 -7) scale(.72)"/><use href="#sfld-crag" transform="translate(5 4) scale(.94 1.16)"/><use href="#sfld-herbs" transform="translate(-21 4) scale(.66)"/><use href="#sfld-fan" transform="translate(12 10) scale(.51)"/></g></g>`,
    `.0<path d="M300 114l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(300 140)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-21 2) scale(.89)"/><use href="#sfld-fan" transform="translate(4 -4) scale(.87)"/><use href="#sfld-briar" transform="translate(19 4) scale(.75)"/><use href="#sfld-chip" transform="translate(-3 11) scale(.61)"/></g></g>`,
    `.0<path d="M352 140l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(352 166)"><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(-12 11) scale(.53)"/><use href="#sfld-chip" transform="translate(-7 12) scale(.31)"/><use href="#sfld-herbs" transform="translate(12 4) scale(.77)"/></g></g>`,
    `.0<path d="M404 166l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(404 192)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(24 -1) scale(.64)"/><use href="#sfld-chip" transform="translate(-12 -9) scale(.48)"/><use href="#sfld-sprig" transform="translate(-24 6) scale(.58)"/></g></g>`,
    `.0<path d="M456 192l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(456 218)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(6 -11) scale(.64)"/><use href="#sfld-sprig" transform="translate(-24 3) scale(.52)"/><use href="#sfld-chip" transform="translate(20 6) scale(.43)"/></g></g>`,
    `.0<path d="M508 218l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(508 244)"><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(-18 7) scale(.43)"/><use href="#sfld-sprig" transform="translate(16 8) scale(.68)"/></g></g>`,
    `=0<path d="M560 244l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(560 270)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-dune"/></g><g data-shore="-y"><use href="#sfld-dune" transform="scale(-1 1)"/></g><g data-shore="y"><use href="#sfld-dune" transform="scale(1 -1)"/></g><use href="#sfld-bar" transform="translate(9 2) scale(.97)"/><use href="#sfld-glint" transform="translate(21 -4) scale(.5)"/><use href="#sfld-glint" transform="translate(4 11) scale(.62)"/></g></g>`,
    `=0<path d="M612 270l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(612 296)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bar" transform="translate(-3 1) scale(1.17)"/><use href="#sfld-glint" transform="translate(7 -11) scale(.61)"/><use href="#sfld-glint" transform="translate(-22 4) scale(.56)"/><use href="#sfld-chip" transform="translate(12 8) scale(.54)"/></g></g>`,
    `=0<path d="M664 296l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(664 322)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-dune" transform="scale(-1 -1)"/></g><use href="#sfld-bar" transform="translate(-4 -2) scale(.94)"/><use href="#sfld-glint" transform="translate(16 3) scale(.67)"/><use href="#sfld-glint" transform="translate(-9 10) scale(.78)"/></g></g>`,
    `.0<path d="M716 322l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(716 348)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(-8 6) scale(.97)"/><use href="#sfld-sprig" transform="translate(12 8) scale(.74)"/><use href="#sfld-chip" transform="translate(21 2) scale(.56)"/><use href="#sfld-bloom" transform="translate(1 -7) scale(.6)"/></g></g>`,
    `.0<path d="M768 348l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(768 374)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bloom" transform="translate(-17 6) scale(.86)"/><use href="#sfld-sprig" transform="translate(-9 9) scale(.64)"/><use href="#sfld-sprig" transform="translate(14 -1) scale(.65)"/></g></g>`,
    `.0<path d="M820 374l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(820 400)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(16 -1) scale(.72)"/><use href="#sfld-chip" transform="translate(23 5) scale(.55)"/><use href="#sfld-sprig" transform="translate(-12 -3) scale(.71)"/><use href="#sfld-bloom" transform="translate(3 10) scale(.77)"/></g></g>`,
    `.0<path d="M872 400l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(872 426)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(-17 0) scale(.79)"/><use href="#sfld-bloom" transform="translate(-5 7) scale(.78)"/><use href="#sfld-sprig" transform="translate(17 -4) scale(.86)"/><use href="#sfld-briar" transform="translate(11 9) scale(.75)"/></g></g>`,
    `.0<path d="M248 140l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(248 166)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-17 6) scale(.8)"/><use href="#sfld-chip" transform="translate(18 -3) scale(.7)"/><use href="#sfld-boulder" transform="translate(4 3) scale(1.2 1.4)"/><use href="#sfld-fan" transform="translate(18 7) scale(.66)"/><use href="#sfld-bloom" transform="translate(-8 10) scale(.7)"/></g></g>`,
    `.0<path d="M300 166l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(300 192)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bloom" transform="translate(-13 -4) scale(.8)"/><use href="#sfld-sprig" transform="translate(-22 1) scale(.73)"/><use href="#sfld-herbs" transform="translate(21 2) scale(.5)"/><use href="#sfld-sprig" transform="translate(5 12) scale(.64)"/></g></g>`,
    `.0<path d="M352 192l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(352 218)"><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(-7 3) scale(.58)"/><use href="#sfld-sprig" transform="translate(6 -10) scale(.75)"/><use href="#sfld-sprig" transform="translate(23 5) scale(.59)"/></g></g>`,
    `.0<path d="M404 218l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(404 244)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-7 6) scale(.6)"/><use href="#sfld-sprig" transform="translate(16 -2) scale(.46)"/></g></g>`,
    `.0<path d="M456 244l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(456 270)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(3 -9) scale(.74)"/><use href="#sfld-chip" transform="translate(-23 4) scale(.61)"/><use href="#sfld-fan" transform="translate(18 4) scale(.74)"/><use href="#sfld-bloom" transform="translate(2 12) scale(.77)"/></g></g>`,
    `r0<path d="M508 270l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(508 296)"><g clip-path="url(#sfld-limit)"><use href="#sfld-cane" transform="translate(1 0) scale(1 .98)"/><use href="#sfld-sprig" transform="translate(-23 3) scale(.72)"/><use href="#sfld-chip" transform="translate(16 9) scale(.66)"/></g></g>`,
    `=0<path d="M560 296l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(560 322)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-lip"/></g><use href="#sfld-glint" transform="translate(14 9) scale(.68)"/><use href="#sfld-bar" transform="translate(5 -6) scale(.8)"/><use href="#sfld-islet" transform="translate(-9 6) scale(.94)"/></g></g>`,
    `=0<path d="M612 322l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(612 348)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-bank" transform="scale(-1 -1)"/></g><use href="#sfld-bar" transform="translate(-8 -5) scale(.66)"/><use href="#sfld-glint" transform="translate(-18 5) scale(.8)"/><use href="#sfld-islet" transform="translate(11 4) scale(.77)"/><use href="#sfld-glint" transform="translate(0 15) scale(.45)"/></g></g>`,
    `r0<path d="M664 348l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(664 374)"><g clip-path="url(#sfld-limit)"><use href="#sfld-drift" transform="translate(-2 0) scale(1 .98)"/><use href="#sfld-sprig" transform="translate(-26 0) scale(.74)"/><use href="#sfld-bloom" transform="translate(16 7) scale(.7)"/></g></g>`,
    `.0<path d="M716 374l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(716 400)"><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(-3 -8) scale(.47)"/><use href="#sfld-sprig" transform="translate(22 4) scale(.6)"/><use href="#sfld-sprig" transform="translate(-23 -1) scale(.68)"/></g></g>`,
    `.0<path d="M768 400l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(768 426)"><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(14 3) scale(.57)"/><use href="#sfld-sprig" transform="translate(-9 -7) scale(.65)"/><use href="#sfld-chip" transform="translate(-3 5) scale(.51)"/></g></g>`,
    `.0<path d="M820 426l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(820 452)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-fringe" transform="translate(8 3) scale(.87 1.02)"/><use href="#sfld-chip" transform="translate(-19 2) scale(.7)"/><use href="#sfld-fan" transform="translate(-10 10) scale(.68)"/><use href="#sfld-sprig" transform="translate(22 5) scale(.55)"/></g></g>`,
    `.0<path d="M196 166l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(196 192)"><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(-20 4) scale(.62)"/><use href="#sfld-herbs" transform="translate(4 1) scale(.75)"/><use href="#sfld-sprig" transform="translate(21 6) scale(.77)"/><use href="#sfld-fan" transform="translate(-12 -5) scale(.65)"/></g></g>`,
    `.0<path d="M248 192l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(248 218)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(20 4) scale(.58)"/><use href="#sfld-fan" transform="translate(3 10) scale(.75)"/><use href="#sfld-bloom" transform="translate(-10 10) scale(.83)"/><use href="#sfld-sprig" transform="translate(-19 0) scale(.74)"/></g></g>`,
    `r0<path d="M300 218l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(300 244)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bog" transform="translate(1 0) scale(1 .96)"/><use href="#sfld-bloom" transform="translate(-22 5) scale(.76)"/><use href="#sfld-sprig" transform="translate(6 14) scale(.78)"/></g></g>`,
    `.0<path d="M352 244l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(352 270)"><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(2 4) scale(.78)"/><use href="#sfld-chip" transform="translate(19 1) scale(.62)"/><use href="#sfld-sprig" transform="translate(-25 0) scale(.6)"/></g></g>`,
    `.0<path d="M404 270l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(404 296)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(16 -2) scale(.81)"/><use href="#sfld-fan" transform="translate(3 9) scale(.53)"/><use href="#sfld-chip" transform="translate(-10 10) scale(.48)"/><use href="#sfld-bloom" transform="translate(-14 9) scale(.64)"/></g></g>`,
    `.0<path d="M456 296l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(456 322)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-22 4) scale(.84)"/><use href="#sfld-fan" transform="translate(13 8) scale(.65)"/><use href="#sfld-boulder" transform="translate(-5 7) scale(1.16 1.22)"/><use href="#sfld-chip" transform="translate(-8 14) scale(.43)"/><use href="#sfld-bloom" transform="translate(7 -3) scale(.64)"/></g></g>`,
    `~0<path d="M508 322l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(508 348)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-shingle"/></g><use href="#sfld-glint" transform="translate(-22 6) scale(.48)"/><use href="#sfld-glint" transform="translate(11 4) scale(.97)"/><use href="#sfld-glint" transform="translate(3 -9) scale(.58)"/></g></g>`,
    `~0<path d="M560 348l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(560 374)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-shingle" transform="scale(-1 -1)"/></g><use href="#sfld-glint" transform="translate(-16 -4) scale(.86)"/><use href="#sfld-glint" transform="translate(17 -5) scale(.64)"/><use href="#sfld-glint" transform="translate(-5 7) scale(.43)"/></g></g>`,
    `r0<path d="M612 374l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(612 400)"><g clip-path="url(#sfld-limit)"><use href="#sfld-bog" transform="translate(-4 0) scale(.97 .9)"/><use href="#sfld-fan" transform="translate(21 3) scale(.56)"/><use href="#sfld-bloom" transform="translate(-18 8) scale(.76)"/></g></g>`,
    `.1<path d="M664 388l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(664 414)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-15 -2) scale(.56)"/><use href="#sfld-herbs" transform="translate(8 2) scale(.62)"/><use href="#sfld-chip" transform="translate(-26 5) scale(.59)"/></g></g>`,
    `.1<path d="M716 414l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(716 440)"><g data-edge="x"><use href="#sfld-east"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(22 2) scale(.78)"/><use href="#sfld-briar" transform="translate(1 3) scale(1.03 1.1)"/><use href="#sfld-fan" transform="translate(-18 3) scale(.62)"/><use href="#sfld-chip" transform="translate(7 12) scale(.68)"/></g></g>`,
    `.0<path d="M768 452l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(768 478)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-bloom" transform="translate(-15 5) scale(.89)"/><use href="#sfld-sprig" transform="translate(-3 9) scale(.67)"/><use href="#sfld-chip" transform="translate(6 -7) scale(.53)"/><use href="#sfld-fan" transform="translate(17 5) scale(.79)"/></g></g>`,
    `.0<path d="M144 192l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(144 218)"><g clip-path="url(#sfld-limit)"><use href="#sfld-fringe" transform="translate(-2 1) scale(.92)"/><use href="#sfld-sprig" transform="translate(-27 2) scale(.72)"/><use href="#sfld-chip" transform="translate(16 8) scale(.65)"/><use href="#sfld-fan" transform="translate(4 12) scale(.64)"/></g></g>`,
    `.0<path d="M196 218l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(196 244)"><g clip-path="url(#sfld-limit)"><use href="#sfld-crag" transform="translate(-1 4) scale(.83 1.05)"/><use href="#sfld-sprig" transform="translate(-20 4) scale(.73)"/><use href="#sfld-sprig" transform="translate(10 8) scale(.78)"/><use href="#sfld-fan" transform="translate(21 -1) scale(.7)"/></g></g>`,
    `.0<path d="M248 244l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(248 270)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-13 6) scale(.7)"/><use href="#sfld-bloom" transform="translate(-23 1) scale(.73)"/><use href="#sfld-sprig" transform="translate(12 -4) scale(.63)"/><use href="#sfld-fan" transform="translate(19 6) scale(.57)"/></g></g>`,
    `.0<path d="M300 270l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(300 296)"><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(-12 -1) scale(.69)"/><use href="#sfld-sprig" transform="translate(9 -3) scale(.6)"/><use href="#sfld-bloom" transform="translate(17 4) scale(.8)"/><use href="#sfld-chip" transform="translate(-4 10) scale(.34)"/></g></g>`,
    `.0<path d="M352 296l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(352 322)"><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(4 9) scale(.8)"/><use href="#sfld-sprig" transform="translate(-25 6) scale(.74)"/><use href="#sfld-herbs" transform="translate(12 0) scale(.57)"/></g></g>`,
    `r0<path d="M404 322l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(404 348)"><g clip-path="url(#sfld-limit)"><use href="#sfld-drift" transform="translate(5 0) scale(1.13 .97)"/><use href="#sfld-sprig" transform="translate(-25 2) scale(.69)"/><use href="#sfld-bloom" transform="translate(6 13) scale(.62)"/></g></g>`,
    `~0<path d="M456 348l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(456 374)"><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-lip"/></g><use href="#sfld-islet" transform="translate(-17 3) scale(.83)"/><use href="#sfld-glint" transform="translate(13 4) scale(1.11)"/><use href="#sfld-glint" transform="translate(2 13) scale(.46)"/></g></g>`,
    `~0<path d="M508 374l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(508 400)"><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-bank" transform="scale(-1 -1)"/></g><use href="#sfld-islet" transform="translate(13 4) scale(.77)"/><use href="#sfld-glint" transform="translate(-15 -2) scale(.82)"/><use href="#sfld-glint" transform="translate(8 -10) scale(.59)"/></g></g>`,
    `r0<path d="M560 400l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(560 426)"><g clip-path="url(#sfld-limit)"><use href="#sfld-cane" transform="translate(-7 -2) scale(.87 .78)"/><use href="#sfld-sedge" transform="translate(17 -1) scale(.61 .46)"/><use href="#sfld-sprig" transform="translate(-24 1) scale(.79)"/><use href="#sfld-chip" transform="translate(20 4) scale(.43)"/></g></g>`,
    `.1<path d="M612 414l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(612 440)"><g data-edge="y"><use href="#sfld-south"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(21 -3) scale(.64)"/><use href="#sfld-crag" transform="translate(1 2) scale(.95 1.23)"/><use href="#sfld-fan" transform="translate(-21 2) scale(.76)"/><use href="#sfld-herbs" transform="translate(-4 13) scale(.51)"/></g></g>`,
    `.1<path d="M664 440l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(664 466)"><g data-edge="x"><use href="#sfld-east"/></g><g data-edge="y"><use href="#sfld-south"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-herbs" transform="translate(11 -2) scale(.76)"/><use href="#sfld-sprig" transform="translate(-24 -1) scale(.67)"/><use href="#sfld-fan" transform="translate(-7 11) scale(.7)"/><use href="#sfld-chip" transform="translate(16 9) scale(.58)"/></g></g>`,
    `.0<path d="M716 478l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(716 504)"><g data-rim="x"><use href="#sfld-right"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-briar" transform="translate(12 5) scale(.95 1.08)"/><use href="#sfld-sprig" transform="translate(-23 1) scale(.54)"/><use href="#sfld-chip" transform="translate(-6 9) scale(.59)"/><use href="#sfld-bloom" transform="translate(-4 5) scale(.76)"/><use href="#sfld-fan" transform="translate(-2 13) scale(.61)"/></g></g>`,
    `.0<path d="M92 218l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(92 244)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-briar" transform="translate(-18 2) scale(.81)"/><use href="#sfld-briar" transform="translate(6 -1) scale(1.02)"/><use href="#sfld-fan" transform="translate(24 2) scale(.68)"/><use href="#sfld-boulder" transform="translate(-2 9) scale(.77 .6)"/><use href="#sfld-sprig" transform="translate(10 11) scale(.86)"/></g></g>`,
    `.0<path d="M144 244l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(144 270)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-chip" transform="translate(2 -10) scale(.57)"/><use href="#sfld-fan" transform="translate(-25 3) scale(.62)"/><use href="#sfld-fringe" transform="translate(3 9) scale(.74 .86)"/><use href="#sfld-herbs" transform="translate(22 1) scale(.5)"/></g></g>`,
    `.0<path d="M196 270l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(196 296)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-24 -1) scale(.68)"/><use href="#sfld-bloom" transform="translate(-18 5) scale(.76)"/><use href="#sfld-fan" transform="translate(-2 11) scale(.96)"/><use href="#sfld-herbs" transform="translate(16 3) scale(.57)"/></g></g>`,
    `.0<path d="M248 296l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(248 322)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-sprig" transform="translate(-20 3) scale(.68)"/><use href="#sfld-chip" transform="translate(-14 8) scale(.45)"/><use href="#sfld-boulder" transform="translate(4 5) scale(.92 1.15)"/><use href="#sfld-fan" transform="translate(17 9) scale(.65)"/><use href="#sfld-bloom" transform="translate(15 -4) scale(.5)"/></g></g>`,
    `.0<path d="M300 322l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(300 348)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-fringe" transform="translate(-5 5) scale(.9 .92)"/><use href="#sfld-fan" transform="translate(21 3) scale(.73)"/><use href="#sfld-sprig" transform="translate(-24 3) scale(.56)"/><use href="#sfld-chip" transform="translate(0 13) scale(.55)"/></g></g>`,
    `r0<path d="M352 348l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(352 374)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-rush" transform="translate(9 0) scale(.8 .78)"/><use href="#sfld-sedge" transform="translate(-24 5) scale(.51 .46)"/><use href="#sfld-sprig" transform="translate(20 6) scale(.9)"/><use href="#sfld-fan" transform="translate(-4 15) scale(.5)"/></g></g>`,
    `~0<path d="M404 374l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(404 400)"><g data-rim="y"><use href="#sfld-outlet"/></g><g clip-path="url(#sfld-limit)"><g data-shore="-x"><use href="#sfld-bank"/></g><use href="#sfld-glint" transform="translate(15 -7) scale(.67)"/><use href="#sfld-glint" transform="translate(-9 4) scale(.9)"/><use href="#sfld-glint" transform="translate(19 6) scale(.45)"/></g></g>`,
    `~0<path d="M456 400l52 26-52 26-52-26Z" fill="url(#sfld-stream)" stroke="url(#sfld-stream)" stroke-linejoin="round"/><g transform="translate(456 426)"><g data-rim="y"><use href="#sfld-outlet"/></g><g clip-path="url(#sfld-limit)"><g data-shore="x"><use href="#sfld-shingle" transform="scale(-1 -1)"/></g><use href="#sfld-glint" transform="translate(-14 -4) scale(.9)"/><use href="#sfld-glint" transform="translate(9 -10) scale(.68)"/><use href="#sfld-glint" transform="translate(-11 9) scale(.48)"/></g></g>`,
    `r0<path d="M508 426l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(508 452)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-drift" transform="translate(0 0) scale(1 1.03)"/><use href="#sfld-sprig" transform="translate(25 3) scale(.79)"/><use href="#sfld-fan" transform="translate(-4 14) scale(.67)"/></g></g>`,
    `.0<path d="M560 452l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(560 478)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-boulder" transform="translate(-8 6) scale(.84 1.2)"/><use href="#sfld-sprig" transform="translate(8 9) scale(.86)"/><use href="#sfld-fan" transform="translate(-24 0) scale(.68)"/><use href="#sfld-bloom" transform="translate(19 1) scale(.63)"/></g></g>`,
    `.0<path d="M612 478l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(612 504)"><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-fan" transform="translate(-21 0) scale(.69)"/><use href="#sfld-briar" transform="translate(-3 9) scale(.86 .93)"/><use href="#sfld-sprig" transform="translate(16 10) scale(.71)"/><use href="#sfld-chip" transform="translate(6 -6) scale(.76)"/></g></g>`,
    `.0<path d="M664 504l52 26-52 26-52-26Z" fill="url(#sfld-meadow)" stroke="url(#sfld-meadow)" stroke-linejoin="round"/><g transform="translate(664 530)"><g data-rim="x"><use href="#sfld-right"/></g><g data-rim="y"><use href="#sfld-left"/></g><g clip-path="url(#sfld-limit)"><use href="#sfld-briar" transform="translate(16 1) scale(.98)"/><use href="#sfld-briar" transform="translate(-8 2) scale(1 1.23)"/><use href="#sfld-fan" transform="translate(-24 1) scale(.57)"/><use href="#sfld-crag" transform="translate(1 11) scale(.67 .72)"/><use href="#sfld-sprig" transform="translate(12 12) scale(.89)"/></g></g>`
  ];

  const style = `
    #scene { display:grid; grid-template-rows:minmax(0,1fr) 40px; overflow:hidden; color:#f0f5f8; isolation:isolate }
    #scene .sc-field { display:flex; position:relative; gap:16px; min-height:0; min-width:0; background:#08121d }
    #scene [data-lens] { min-width:0; position:relative; flex:1; overflow:hidden; user-select:none; outline:none;
      background:radial-gradient(ellipse at 49% 48%,#1c383e 0%,#122832 54%,#0d1b29 91%); touch-action:pan-y }
    #scene [data-lens]::before { position:absolute; inset:0; content:""; pointer-events:none;
      background-image:radial-gradient(circle,#8fc8c335 1px,transparent 1px); background-size:22px 22px;
      mask-image:radial-gradient(ellipse,#0000 26%,#000 92%) }
    #scene [data-lens]::after { position:absolute; inset:0; content:""; pointer-events:none; box-shadow:inset 0 0 0 1px #2c4555 }
    #scene [data-lens].sc-active::after { box-shadow:inset 0 0 0 2px #66e5c2 }
    #scene [data-lens]:focus-visible::after { box-shadow:inset 0 0 0 3px #ffdc9a }
    #scene [data-lens].sc-pan { touch-action:none; cursor:grab }
    #scene [data-lens].sc-pan:active { cursor:grabbing }
    #scene .sc-plot { position:absolute; width:100%; height:100%; inset:0; pointer-events:none }
    #scene .sc-caption { position:absolute; left:12px; right:8px; top:12px; pointer-events:none; font-size:12px;
      line-height:22px; display:flex; flex-wrap:wrap; gap:4px; align-items:center }
    #scene .sc-caption b, #scene .sc-caption span { background:#0b1927; color:#dce7ec; padding:0 7px; border-radius:4px }
    #scene .sc-caption b { color:#87eed2; font-weight:600; font-variant-numeric:tabular-nums }
    #scene .sc-caption b.sc-inactive { color:#c3d6e5 }
    #scene .sc-mini { position:absolute; left:12px; bottom:12px; padding:4px; background:#0b1927; border:1px solid #668494;
      border-radius:6px; overflow:hidden; color:#c6d3df; font-size:11px; touch-action:none; cursor:crosshair }
    #scene .sc-mini svg { display:block; width:100%; height:auto; aspect-ratio:3 / 2 }
    #scene .sc-mini div { display:flex; justify-content:space-between; gap:3px; line-height:16px; margin-top:2px; white-space:nowrap }
    #scene .sc-key { display:flex; justify-content:space-between; gap:10px; min-width:0; overflow:hidden;
      font-size:12px; color:#cad9e4; background:#101d2c; align-items:center; padding:0 12px; border-top:1px solid #293d50 }
    #scene .sc-key>span { display:flex; gap:6px; align-items:center; white-space:nowrap }
    #scene .sc-key i { width:12px; height:12px; border-radius:2px; border:1px solid #9bb2bf; margin-left:4px }
    #scene .sc-key i:first-child { margin-left:0 }
    #scene .sc-key strong { color:#7eecd0; font-weight:550; overflow:hidden; white-space:nowrap; text-overflow:ellipsis }
    #scene .sc-gap { flex:1; display:grid; place-items:center; height:100%; line-height:1.8; color:#d3e1ea; text-align:center }
    #scene .sc-ferry { position:absolute; border:1px solid #7296ac; color:#ecf4fa; background:#122738; padding:0 10px;
      transform:translate(-50%,-50%); min-height:44px; min-width:44px; border-radius:8px; cursor:pointer;
      display:flex; align-items:center; justify-content:center; white-space:nowrap; line-height:1.4; gap:6px; font-size:13px }
    #scene .sc-ferry svg { width:30px; height:30px; color:inherit; flex:none }
    #scene .sc-ferry b { font-size:12px; color:#aac4d5; font-weight:500 }
    #scene .sc-ferry:hover { background:#214558 }
    #scene .sc-ferry[data-center=true] { box-shadow:0 0 0 3px #122333, 0 0 0 4px #84bae6; color:#bfe2ff }
    #scene .sc-ferry[aria-pressed=true] { background:#183f41; color:#8effde; border:2px solid #66e5c2 }
    #scene .sc-ferry[data-note] { font-size:12px; font-weight:500; background:#12333b; color:#adf9e5; border:1px dashed #78b4b1; gap:0 }
    #scene .sc-ferry[data-note=F] { background:#302b26; color:#ffdba3; border-color:#dbb071 }
    #scene .sc-ferry[data-note]:hover { border-style:solid; filter:brightness(1.2) }
    #scene .sc-ferry:focus-visible { outline:3px solid #ffdc9a; outline-offset:2px }
    #scene .sc-tiny .sc-ferry { padding:0 6px; font-size:12px; gap:4px }
    #scene .sc-tiny .sc-ferry svg { display:none }
    #scene .sc-choices { position:absolute; left:50%; top:46%; display:flex; gap:6px; padding:6px; border-radius:6px;
      background:#0b1927; border:1px solid #7a96a7; transform:translate(-50%,-50%) }
    #scene .sc-choices button { min-height:44px; min-width:48px; white-space:nowrap }
  `;

  const $ = selector => document.querySelector(selector);
  const el = (tag, cls, parent) => {
    const child = document.createElement(tag);
    child.className = cls;
    parent.append(child);
    return child;
  };
  const ink = '#0b1927', mint = '#75f3cf', blue = '#79b8ff', coral = '#ff927e';
  const tileInk = {'.':'#85975f',r:'#c4b869','=':'#66aaa4','~':'#28515e'};
  const kindName = {worker:'工人',workshop:'工坊',scout:'斥候',beacon:'烽台'};
  const names = {W:'西坡',F:'渡口',S:'南外路',G:'东门',I:'内侧'};
  const nodeOrder = Object.keys(names);
  const levels = [1,1.5,2,3,4,6,8];
  const constrain = (n, max) => Math.max(0, Math.min(max,n));
  const valid = (x,y) => x>=0 && y>=0 && x<12 && y<8;
  const P = (x,y,h=0) => [456 + 52*(x-y), 36 + 26*(x+y) - 12*h];
  function xy(u,v,h=0) {
    const a=(u-456)/52, b=(v-36+12*h)/26;
    return [(b+a)/2,(b-a)/2];
  }
  function cameraTransform(camera,w,h) {
    const k=camera.zoom*Math.min(w/1120,h/608);
    const [u,v]=P(...camera.at);
    const x=w/2-k*u, y=h/2-k*v;
    return {
      w,h,k,x,y,
      screen:(a,b)=>[x+k*a,y+k*b],
      plane:(a,b)=>[(a-x)/k,(b-y)/k]
    };
  }

  // This projection is the only SG-02 input used by the plotted map,
  // the inset, picking, labels and follow. No hidden geometry in any SVG.
  function project({observer,map,objects}) {
    const inside=(x,range)=>!!range && x>=range[0] && x<range[1];
    const read=x=>inside(x,map.explored_x);
    const live=x=>inside(x,map.visible_x);
    const cells=[], roster=[], at=(x,y)=>valid(x,y) && cells[y*12+x];
    for (let y=0;y<8;y++) for (let x=0;x<12;x++) {
      const seen=read(x);
      const h=seen ? Number(map.height_tiles[y][x]) : 0;
      const terrain=seen ? map.rows[y][x] : null;
      const [u,v]=P(x,y,h);
      cells.push({x,y,h,u,v,terrain,seen,live:live(x)});
    }
    const sorted=cells.slice().sort((a,b)=>a.x+a.y-b.x-b.y || a.y-b.y);
    const ground=sorted.map(({x,y,h,u,v,terrain,seen,live})=>{
      const top='M'+u+' '+v+'l52 26-52 26-52-26Z';
      if (!seen) return '<path data-cover="unexplored" d="'+top+'" fill="#1b2d40" stroke="#25394a" stroke-width="0.85"/>';
      const source=swatches[y*12+x];
      const original=source.slice(0,2)===terrain+h;
      // Terrain edits can invalidate motifs on a neighbouring tile as well.
      // Bind each cliff to the two projected heights, as in hitTile().
      let design=original ? source.slice(2).replace(/<g data-(edge|shore)="([-xy]+)">.*?<\/g>/g,(g,type,d)=>{
        if(type==='edge') return '';
        const xx=x+Number(d==='x')-Number(d==='-x');
        const yy=y+Number(d==='y')-Number(d==='-y');
        const neighbour=at(xx,yy);
        return neighbour?.seen && swatches[yy*12+xx].slice(0,2)===neighbour.terrain+neighbour.h ? g : '';
      }) : '<path d="'+top+'" fill="'+tileInk[terrain]+'"/>';
      if(h>0) for(const [axis,side,t] of [['x','east',at(x+1,y)],['y','south',at(x,y+1)]]) {
        if(t?.seen && h>t.h) design+='<g data-edge="'+axis+'" transform="translate('+u+' '+(v+26)+')"><use href="#sfld-'+side+'"/></g>';
      }
      const veil=live ? '' : '<path data-cover="explored" d="'+top+'" fill="url(#sfld-memory)"/>';
      return '<g data-x="'+x+'" data-y="'+y+'" data-terrain="'+terrain+'" data-h="'+h+'">'+design+veil+'</g>';
    }).join('');
    for(const [id,obj] of Object.entries(objects)) {
      if(!/^\d+#\d+$/.test(id) || !kindName[obj.kind] || !obj.xy) continue;
      const [x,y]=obj.xy, cell=at(Math.floor(x),Math.floor(y));
      if (!cell?.live) continue;
      const building=obj.kind==='beacon' || obj.kind==='workshop';
      const enemy=observer!=='all' && obj.owner!==(observer==='U'?'A':'B');
      const details=enemy ? {owner:obj.owner,kind:obj.kind,heading_deg:obj.heading_deg,xy:obj.xy,action:{kind:obj.action.kind}} : obj;
      roster.push({...details,id,x,y,building,terrain:cell.terrain,foot:P(x,y,cell.h)});
    }
    roster.sort((a,b)=>a.x+a.y-b.x-b.y || a.y-b.y || b.building-a.building || a.id.localeCompare(b.id));
    return {cells, at, ground, sorted, roster};
  }

  function hitTile(u,v) {
    for (let i=grid.sorted.length-1;i>=0;i--) {
      const t=grid.sorted[i];
      // Chromium rounds pointer coordinates to float32. Normalize only a
      // numerical tie at a grid line, not nearby visible pixels.
      const [x,y]=xy(u,v,t.h).map(a=>Math.abs(a-Math.round(a))<1e-5?Math.round(a):a);
      if (Math.floor(x)===t.x && Math.floor(y)===t.y) return t;
      if(t.h===0) continue;
      const dx=u-t.u;
      const other=dx>=0 ? grid.at(t.x+1,t.y) : grid.at(t.x,t.y+1);
      const top=t.v+52-Math.abs(dx)/2;
      if(Math.abs(dx)<=52 && other?.seen && v>=top && v<=top+12*(t.h-other.h) && t.h>other.h) return t;
    }
  }


  // S1 supplies discrete poses. Only the source row changes a foot or facing.
  const surfacePaint = `
    <pattern id="sfld-memory" patternUnits="userSpaceOnUse" width="9" height="9">
      <path d="M0 0H9V9H0Z" fill="#081a2b" opacity=".57"/>
      <path d="M0 9L9 0" stroke="#90adbe" opacity=".44" stroke-width="1.4"/>
    </pattern>
    <linearGradient id="sfld-stone" x1=".15" x2=".75" y2="1">
      <stop stop-color="#fff2cc"/><stop offset=".56" stop-color="#cdb89b"/><stop offset="1" stop-color="#816956"/>
    </linearGradient>
    <linearGradient id="sfld-tile" x2=".3" y2="1">
      <stop stop-color="#93d9ff"/><stop offset=".5" stop-color="#3989bd"/><stop offset="1" stop-color="#184568"/>
    </linearGradient>
    <linearGradient id="sfld-cloak" x2=".65" y2="1">
      <stop stop-color="#ffd69a"/><stop offset=".32" stop-color="#e97054"/><stop offset=".83" stop-color="#9d433e"/><stop offset="1" stop-color="#622e3b"/>
    </linearGradient>
    <radialGradient id="sfld-dusk"><stop stop-color="#0c1617" stop-opacity=".84"/><stop offset="1" stop-color="#101f23" stop-opacity="0"/></radialGradient>`;

  function foundation() {
    return `<path fill="#343441" stroke="#232c30" d="M-34 0 0-17 34 0 0 17Z"/>
      <path fill="#897162" d="M-34-5 0 12V17L-34 0Z"/>
      <path fill="#66574f" d="M0 12 34-5V0L0 17Z"/>
      <path fill="url(#sfld-stone)" d="M-34-5 0-22 34-5 0 12Z"/>
      <path stroke="#f6dcaf" fill="none" stroke-width="1.3" d="M-34-5 0 12 34-5"/>
      <path stroke="#3c3b36" fill="none" stroke-width=".9" d="M-27-1v4m8 0v4m9 0v5m11-1v5m9-9v5m9-9v4m8-8v4"/>
      <path fill="#48372f" d="M-27-5 0-19 27-5 0 9Z"/>
      <path fill="#b79062" d="M-25-6 0-18 25-6 0 6Z"/>`;
  }

  const knownProgress=value=>Number.isFinite(value) && value>=0 && value<=100;
  function workshop(o, fine) {
    // In S1 the standing workshop can be idle or producing. Neither action
    // discloses a percentage, a queue item, or the time of completion.
    const known=knownProgress(o.progress_pct);
    const done=known ? o.progress_pct===100 : ['produce','idle'].includes(o.action.kind);
    if(!known && !done) {
      // Plan outline and a tool mark, not a particular construction stage.
      return `<g stroke-linejoin="round">
        <path d="M-34 0 0-17 34 0 0 17Z" fill="#284052" stroke="#99caf0" stroke-width="1.6"/>
        <path d="M-26-3v-25L0-41 26-28V-3M-26-28 0-15 26-28M0-15V9M-26-3 0 9 26-3"
          stroke="#ffe2ac" stroke-width="1.7" stroke-dasharray="4 3" fill="none"/>
        <g transform="translate(0 -25) rotate(35)" stroke="#362c2c" stroke-width="1.5">
          <path fill="#eebe72" d="M-3-5H3V17H-3Z"/>
          <path fill="#b6d5e6" d="M-12-11H10V-2H-12Z"/><path d="M-10-9H8" stroke="#f8f2dc"/>
        </g></g>`;
    }
    const framed=done || o.progress_pct>=50, roof=done || o.progress_pct>=75;
    const poles=[[-25,-6],[0,-18],[25,-6],[0,7]].map(([x,y])=>
      `<g transform="translate(${x} ${y})"><path fill="#4f3029" d="M-2 0h5v-${framed?32:10}h-5Z"/>
      <path fill="#d99f5c" d="M-2-1h2v-${framed?31:9}h-2Z"/><path fill="#f3ce83" d="M-2-${framed?32:10}h5v1h-5z"/></g>`).join('');
    const tileLines=fine ? `<path stroke="#10314c" stroke-width=".9" d="M-26-43l34 17M-22-48l34 17M-18-53l34 17M-14-58l34 17"/>
      <path stroke="#bbebff" opacity=".5" stroke-width=".8" d="M-26-44l33 16M-22-49l33 16M-18-54l33 16M-14-59l33 16M-7-58l-17 21m24-17-17 21M7-51-10-30M14-47-3-26"/>` : '';
    const side=`<g stroke="#4a302a" stroke-linejoin="round">
      <path fill="#c28c4d" d="M-26-6v-28L0-21 26-34V-6L0 7Z"/>
      <path fill="#674537" d="M0 7V-21L13-42 26-34V-6Z"/>
      <path fill="#f1d89e" d="M-24-8v-20l20 10V1Z"/>
      <path fill="#a37245" d="M-23-23-4 0M-23-8-4-18" stroke-width="2"/>
      <path fill="#221f29" d="M7 2v-15q0-7 5-9t6 4V-4Z"/>
      <path fill="#77533f" d="M8 1v-14l5-3v14Z"/>
      <path fill="#492b22" d="M-23-16v-8l6 3v8Z"/><path fill="#ffcf6d" d="M-22-18v-4l3 1v4Z"/>
      <path fill="#39261d" d="M-29-29 0-14 27-28v-8L0-22-29-36Z"/>
      <path fill="#a9784a" d="M-28-32 0-18 26-31v-3L0-21-28-35Z"/>
      </g>`;
    const ridge=`<path fill="#1a3450" stroke="#252f3a" d="M-14-63 16-48 33-35 2-29Z"/>
      <path fill="#254062" d="M-32-36 2-18 19-42-15-60Z"/>
      <path fill="url(#sfld-tile)" stroke="#143953" d="M-32-39 2-22 19-45-15-62Z"/>
      ${tileLines}<path fill="#d3eced" d="M-17-62l3-2 35 17-3 2Z"/>
      <path fill="#37628b" d="M-17-62l35 17v3l-35-17Z"/>
      <path fill="#112c48" d="M2-22l16-23 15 10-3 4-12-8L3-18Z"/>
      <path stroke="#8cc4ef" fill="none" stroke-width="1.4" d="M-31-38 2-22 18-45 33-35"/>
      <path stroke="#eab770" fill="none" stroke-width="1.5" d="M6-23l12-16 11 8"/>`;
    const tag=o.action.kind==='produce' ? '▶' : o.queue?.[0]?.state==='waiting' ? 'Ⅱ' : o.order?.state==='issued' ? '!' : '';
    const sign=tag ? `<g transform="translate(18 -20)"><rect x="-7" y="-5" width="14" height="12" rx="1.5" fill="#1b2c37" stroke="#ebc480"/>
      <text fill="#ffe4a1" font-size="9" text-anchor="middle" y="4">${tag}</text></g>` : '';
    const scaffold=`<g stroke-linejoin="round">
      <path fill="none" stroke="#442f25" stroke-width="3.4" d="M-31-4v-35M-15 5v-36M2 12v-34M-31-24 2-7M-30-30-14 3-1-17"/>
      <path fill="none" stroke="#e3ae64" stroke-width="1.6" d="M-32-4v-35M-16 5v-36M1 12v-34M-32-25 2-8M-31-30-15 3-2-17"/>
      <path fill="#dfb16f" stroke="#482f21" d="M-35-29l6-3L6-14l-6 3Z"/>
      <path d="M-31-28l15 7m-16-4 3 1m12 7 3 1" stroke="#ffe4a1" stroke-width="1.5"/></g>`;
    return foundation() + (framed ? side : '<path stroke="#e6c187" stroke-width="2" d="M-10-11L9-2M-15-9 4 0"/>') + poles +
      (framed ? '<path stroke="#6e4432" stroke-width="3" fill="none" d="M-26-37 0-50 26-37 0-24Z M-26-37-14-59 0-50 M0-24 14-45 26-37 M-14-59 14-45"/>' : '') +
      (roof ? (done ? ridge : `<g transform="translate(-7 -6) scale(.74 .84)">${ridge}</g>`) : '') +
      (done ? `<path stroke="#533d2c" stroke-width="1.8" d="M-9-58v-16"/><path fill="#4381cc" stroke="#143b67" d="M-9-73q9 4 16 0l-4 4 4 4q-9 4-16 0Z"/>
        <circle cx="-4" cy="-68" r="2" fill="#d3f0ff"/>${sign}` : framed ? scaffold : '');
  }

  function beacon(fine) {
    return foundation()+`<path fill="url(#sfld-stone)" stroke="#564336" d="M-19-5-13-51H13L19-5 0 5Z"/>
      <path fill="#786559" d="M0 5V-46L13-51 19-5Z"/>
      <path fill="#e7c48c" d="M-19-7 0 2v3L-19-4Z"/>
      ${fine?'<path stroke="#695848" fill="none" opacity=".8" d="M-18-12 0-3 18-12M-17-20 0-12 17-20M-16-28 0-20 16-28M-15-35 0-28 15-35M-9-16v8m4-14v8m-5-18v8m18 1v7m4-17v7"/>':''}
      <path fill="#28222a" d="M-11-19l4 2v-10l-3-2ZM6-24l3-1v-9l-3 2Z"/>
      <path stroke="#4b3329" stroke-width="3" fill="none" d="M-11-24-23-48M11-24 23-48M0-13v-29"/>
      <path stroke="#392727" fill="#763c32" d="M-26-48 0-62 26-48V-43L0-30-26-43Z"/>
      <path fill="#ce9259" d="M-26-48 0-62 26-48 0-35Z"/>
      <path fill="#51372d" d="M-12-50-15-63H15L11-50Q0-42-12-50Z"/>
      <ellipse rx="15" ry="6.5" cy="-63" stroke="#361f22" fill="#db9d5b"/><ellipse rx="12" ry="4.2" cy="-63" fill="#221d21"/>
      <path stroke="#f2bd74" fill="none" d="M-12-60l3 11m4-8 2 10m8-10-2 10m9-13-3 11"/>
      <path stroke="#311f21" stroke-width="2.5" fill="none" d="M-24-47v-10L0-44 24-57v10M0-45v11M-12-51v11m24-11v11"/>
      <path fill="#aa4235" stroke="#512a29" d="M-20-45l10 5v19l-5 2-5-7Z"/>
      <path fill="#ffe0b1" d="M-15-36l3 6-3 3-3-6Z"/>`;
  }

  function worker(o,fine) {
    const raised = o.action?.kind==='build';
    return `<g stroke-linejoin="round" stroke-width="1">
      <path fill="#3d3230" stroke="#1d292d" d="M-8-16-7-4-9-1-3 0-1-12 3-9 5-2 10-3 7-6 8-15Z"/>
      <path fill="#dbaa6d" d="M-7-11h4l-1 5-3-1zm10 0 4-1v5l-3 1Z"/>
      <path fill="#336ba1" stroke="#132942" d="M-6-31H6L9-18 6-10H-6L-9-18Z"/>
      <path fill="#61a4d8" d="M-6-30 0-29-2-19-7-18Z"/><path fill="#24517c" d="M0-24 8-26 8-14 3-10Z"/>
      <path fill="#f4dfad" d="M-5-31l-5 5-2 8 4 3 5-6Z"/>
      <path fill="#6d4434" d="M-8-17l16-2v3l-16 2Z"/><path fill="#f9bb64" d="M-2-18h4v3h-4Z"/>
      <g transform="${raised?'translate(10 -28) rotate(-20)':'translate(9 -15) rotate(54)'}">
        <path stroke="#332420" stroke-width="3" d="M0 6V-11"/><path stroke="#f0b37a" stroke-width="1.5" d="M0 6V-11"/>
        <path fill="#694833" stroke="#302822" d="M-6-14H6V-8H-6Z"/><path fill="#d49f6f" d="M-6-14H5V-12H-6Z"/>
        <path fill="#f4dbaf" d="M-6-14h3v6h-3Z"/><circle r="2.7" fill="#db915c" stroke="#61392e"/>
      </g>
      <path fill="#e6cd92" stroke="#4f3b31" d="${raised?'M-10-22Q-7-17-1-21L8-29 11-25-2-15-10-17Z':'M-8-24Q-3-19-1-19L9-18 9-13-3-14-10-20Z'}"/>
      <path fill="#e5a671" stroke="#533225" d="M-4-36h10l2 5-4 4-8-2Z"/>
      <path fill="#51352b" d="M-5-35l9-1-2 8-7-1Z"/>
      <path fill="#dbb464" stroke="#544023" d="M-9-35q9-13 18-3l3 4q-11 5-21 0Z"/>
      <path fill="#ffdf8e" d="M-8-35Q-2-46 7-40L2-36Z"/>
      ${fine?'<path fill="none" stroke="#80532b" d="M-4-38q6 3 12-1M-6-36l3 1M-6-24l2 2"/><path stroke="#ecf9ff" d="M-4-26l-1 4"/>':''}
      <circle cx="-6" cy="-26" r="2.6" fill="${blue}" stroke="#d3efff"/></g>`;
  }

  function scout(o,fine) {
    const heading=o.heading_deg*Math.PI/180;
    const forward=Math.sin(heading)>Math.cos(heading), west=Math.sin(heading)+Math.cos(heading)<0;
    const walking=o.action?.kind==='move';
    // A held illustration, never a source gait phase. Only the observed
    // ground under the foot can justify a shallow-water pose.
    const wading=walking && o.terrain==='=';
    const lead=walking && (o.x+o.y)%1!==0;
    const boot=walking ? lead ? 'M-5-16-3-10 5-6 6-1 10 0 9-6 2-14Z' :
      (wading?'M-6-14-6-8-2-1 5 0 4-3 0-4 2-13Z':'M-6-14-9-7-13-6-12-2-6-3 1-12Z') : 'M-6-14-6-4-8-1-2 0 0-13Z';
    return `<g transform="scale(${west?-1:1},1)" stroke-linejoin="round">
      <path fill="#263c45" stroke="#1d2425" d="${walking?(lead?'M2-17-5-12-8-4-2-2 3-10Z':'M-1-13 4-7 7-2 13-1 12-4 7-5 6-14Z'):'M1-16 4-4 9-3 8-6 6-15Z'}"/>
      <path fill="#553c30" stroke="#251e1e" d="${boot}"/>
      <path fill="#c18357" d="M-3-17 5-14 4-10-4-12Z"/>
      <path fill="#424653" stroke="#241f25" d="M-6-31H6L9-18 6-10H-6L-9-18Z"/>
      <path fill="#e8bd80" d="M-6-19 7-18 7-15-6-16Z"/>
      <path fill="#412c28" d="M-3-31 7-17 5-14-6-28Z"/>
      <path fill="#bd774a" stroke="#412620" d="M2-20 9-18 7-11 1-13Z"/>
      <path fill="#f4bd79" d="M3-19 8-17 5-15Z"/>
      <path fill="url(#sfld-cloak)" stroke="#4b2630" d="${forward?'M-3-33 7-29 9-24 1-25-4-19-13-14-19-16-12-21-10-27Z':'M-3-33 8-29 7-20 3-12-6-14-15-11-11-20-12-26Z'}"/>
      <path fill="#f4a76b" d="M-11-26-3-32 4-30-2-29-8-25-12-20Z"/>
      <path fill="#723831" d="M-8-27-8-21-14-16-9-24Z"/>
      <path fill="#ddd0a4" stroke="#4f392d" d="${walking?(lead?'M-5-26-9-20-13-22-16-18-8-15 0-22Z':'M-4-25 0-19 8-23 10-19 0-14-7-20Z'):'M-5-26-7-17-3-13 0-15-3-20 0-23Z'}"/>
      <path fill="#fce0b4" d="M-3-34h10l3 4-4 3-5-1Z"/>
      <path fill="url(#sfld-cloak)" stroke="#4d2929" d="M-9-30-5-39-9-43 2-41Q8-40 9-34L4-33 0-29 0-26-8-28Z"/>
      <path fill="#fedca0" d="M-8-42 1-40 5-37-2-39Z"/>
      ${forward?'<path fill="#34282b" d="M1-34l6-1 1 4-4 2-4-1Z"/><path stroke="#ffe6af" d="M5-32h2"/>':'<path fill="#8e3a35" d="M-6-36 5-37 6-30 2-27-7-30Z"/>'}
      ${fine?'<path stroke="#ffc382" fill="none" d="M-6-31l4-6 7 1M2-13l5 1"/><circle cx="5" cy="-15" r=".8" fill="#ffea85"/>':''}
      <path fill="${coral}" stroke="#ffe8a8" d="M-5-28l3 3-3 3-3-3Z"/></g>`;
  }


  const figures={worker,scout,beacon,workshop};
  function sign(o,size,color) {
    return o.owner==='A' ? `<circle r="${size}" fill="${color}"/>` :
      `<path fill="${color}" d="M0-${size} ${size} 0 0 ${size}-${size} 0Z"/>`;
  }

  function paintUnit(o,pt) {
    const [x,y]=pt.screen(...o.foot), k=pt.k, small=k*104<40, fine=k*104>=88;
    const chosen=o.id===state.selected, color=o.owner==='A'?blue:coral;
    const ring=small ? 11 : (o.building?43:19)*k;
    const rY=small?11:ring*.5;
    const halo=chosen ? `<g fill="none" transform="translate(0 ${small?-7:0})">
      <ellipse rx="${ring}" ry="${rY}" stroke="${ink}" stroke-width="5"/>
      <ellipse rx="${ring}" ry="${rY}" stroke="${mint}" stroke-width="2"/>
      <ellipse rx="${ring+4}" ry="${rY+3}" stroke="${mint}" stroke-width="1.2" pathLength="100" stroke-dasharray="39 11" stroke-dashoffset="-5"/></g>` : '';
    const h=o.heading_deg*Math.PI/180;
    const angle=Math.atan2(Math.sin(h)-Math.cos(h),2*(Math.sin(h)+Math.cos(h)))*180/Math.PI;
    const facing=o.action.kind==='move' || o.action.kind==='build' ? `<path transform="rotate(${angle}) translate(25)" fill="${color}" stroke="${ink}" stroke-width="1.5" d="M-6-6 6 0-6 6-3 0Z"/>` : '';
    const figure=small ? `<g transform="translate(0 -7)" stroke="${ink}" stroke-width="1">
        ${sign(o,o.owner==='A'?7:8,color)}
        <path fill="${ink}" d="${o.building?'M-3 3v-4l3-2 3 2v4Z':'M-1-1a1.6 1.6 0 1 1 2 0L3 3h-6Z'}"/></g>` :
      `<g transform="scale(${k})">${facing}${figures[o.kind](o,fine)}</g>`;
    const body=`<g data-object="${o.id}" data-foot="${o.foot}" data-heading="${o.heading_deg}" data-action="${o.action.kind}" data-selected="${chosen}" transform="translate(${x} ${y})">
        <ellipse cx="${3*k}" cy="${2*k}" rx="${(o.building?49:21)*k}" ry="${(o.building?23:9)*k}" fill="url(#sfld-dusk)"/>${halo}${figure}</g>`;
    return {o,x,y,body,chosen,small,k,color};
  }

  function labelUnits(rendered,pt) {
    const {w,h}=pt, occupied=[], lines=[];
    const collides=([a,b,c,d])=>occupied.some(([l,t,r,j])=>a<r && c>l && b<j && d>t);
    occupied.push([0,0,175,38],[w-65,0,w,73],[w-175,h-62,w,h],[0,h-(w<435?108:132),w<435?112:166,h]);
    for(const {o,x,y,k,small} of rendered) {
      const d=small?10:(o.building?36:18)*k;
      occupied.push([x-d,y-(small?14:(o.building?75:44)*k),x+d,y+(o.building?18:4)*k]);
    }
    for(const {o,x,y,k,color,chosen,small} of rendered.slice().sort((a,b)=>b.chosen-a.chosen)) {
      if(x<0 || y<0 || x>w || y>h) continue;
      const q=o.queue?.[0];
      let extra=chosen && !small?' · 选中':'';
      if(o.kind==='workshop') {
        if(!knownProgress(o.progress_pct)) {
          if(o.action.kind==='building') extra+=' · 建造中';
          if(o.action.kind==='produce') extra+=' · 生产中';
        } else if(!small && w>=490) {
          if(q && ['active','waiting'].includes(q.state))
            extra+=' · '+(q.state==='active'?'在产':'等待')+(knownProgress(q.progress_pct)?q.progress_pct+'%':'');
          else if(o.progress_pct<100) extra+=' '+o.progress_pct+'%';
          else if(o.order?.state==='issued') extra+=' · 下令';
        }
      }
      const label=kindName[o.kind]+extra;
      const width=32+Array.from(label).reduce((n,c)=>n+(/[\u4e00-\u9fa5]/.test(c)?12:6.8),0);
      const top=y-(small?15:(o.building?(o.progress_pct===25?33:o.action.kind==='building' && !knownProgress(o.progress_pct)?44:76):44)*k)-4;
      const spread=small?19:(o.building?39:22)*k+8;
      const pos=[
        [x-width/2,top-26],[x-width/2+(o.kind==='scout'?28:-28),top-28],[x-width/2,y+(small?2:(o.building?21:7)*k)+10],
        [x+spread,top+10],[x-width-spread,top+10],[x+spread,y+3],[x-width-spread,y+3],[x-width/2,top-45],[x-width/2,top-59]
      ].find(([a,b])=>a>4 && b>5 && a+width<w-4 && b+23<h-6 && !collides([a-2,b-3,a+width+2,b+26]));
      if(!pos) continue;
      const [u,v]=pos;
      occupied.push([u,v,u+width,v+23]);
      const stemX=u+constrain(x-u,width), stemY=v+constrain(y-v,23);
      const unitY=stemY<top?top:y;
      const distance=Math.hypot(x-stemX,unitY-stemY);
      const length=Math.max(0,distance-5);
      const stem=distance>6?`<path stroke="#cee5eb" stroke-width="1" opacity=".8" d="M${stemX} ${stemY}l${(x-stemX)*length/distance} ${(unitY-stemY)*length/distance}"/>`:'';
      lines.push(`${stem}<g transform="translate(${u} ${v})">
        <rect width="${width}" height="23" rx="4" fill="${ink}" stroke="${chosen?mint:'#7392a7'}"/>
        <g transform="translate(13 11.5)">${sign(o,o.owner==='A'?7.5:9,color)}
          <text text-anchor="middle" font-size="10" font-weight="800" y="3.4" fill="#081724">${o.owner}</text></g>
        <text x="26" y="16" font-size="12" font-weight="600" fill="${chosen?mint:'#f1f6f9'}">${label}</text></g>`);
    }
    return lines.join('');
  }

  function drawMarsh(pane,camera,w,h) {
    const pt=cameraTransform(camera,w,h);
    camera.pt=pt;
    const remap=markup=>markup.replaceAll('sfld-', 'sfld-'+pane.dataset.lens+'-');
    if (pane.scGround!==grid.ground || !pane.querySelector('.sc-earth')) {
      pane.scGround=grid.ground;
      pane.scUnits=null;
      pane.innerHTML=remap(`<svg aria-hidden="true" class="sc-plot" xmlns="http://www.w3.org/2000/svg">
        <defs>${brushes}${surfacePaint}</defs><g class="sc-earth">
        <path fill="#030f16" opacity=".5" d="M456 49 1080 361 664 569 40 257Z"/>
        ${grid.ground}</g><g class="sc-objects"></g><g class="sc-compass"></g></svg><div class="sc-caption"></div>`);
    }
    pane.querySelector('.sc-earth').setAttribute('transform',`translate(${pt.x} ${pt.y}) scale(${pt.k})`);
    let mark='';
    if (state.cell) {
      const t=grid.at(...state.cell);
      if(t?.seen) mark=`<path transform="translate(${pt.x} ${pt.y}) scale(${pt.k})" fill="${mint}" fill-opacity=".18"
        stroke="${mint}" stroke-width="2" vector-effect="non-scaling-stroke" d="M${t.u} ${t.v}l52 26-52 26-52-26Z"/>`;
    }
    const units=grid.roster.map(o=>paintUnit(o,pt));
    const markup=remap(mark+units.map(x=>x.body).join('')+labelUnits(units,pt));
    if(pane.scUnits!==markup) {
      pane.querySelector('.sc-objects').innerHTML=markup;
      pane.scUnits=markup;
    }
    const compass=pane.querySelector('.sc-compass');
    if(!compass.firstChild) compass.innerHTML=`<circle r="19" fill="${ink}" stroke="#648191"/>
      <path stroke="#688594" d="M-7-13 7 13"/><path d="M-14 7-2-4 2 4Z" fill="#728fa5"/>
      <path d="M14-7-2-4 2 4Z" fill="#ebf8f7"/><text x="18" y="-16" font-size="11" text-anchor="middle" fill="#cedee9">北</text>`;
    compass.setAttribute('transform','translate('+(w-39)+' 41)');
    const current=active===pane.dataset.lens;
    pane.querySelector('.sc-caption').innerHTML=`<b class="${current?'':'sc-inactive'}">${pane.dataset.lens==='A'?'主镜':'副镜'}　${camera.zoom}×</b>`+
      (camera.follow?`<span>跟随 · ${kindName[state.objects[camera.follow].kind]}</span>`:'');
  }

  // Clip in the base plane, closing the polygon along the actual map edge.
  // Otherwise a camera containing the whole map has no visible perimeter.
  function clipped(points) {
    for(const [axis,limit] of [[0,0],[0,120],[1,0],[1,80]]) {
      const next=[];
      const inside=p=>limit ? p[axis]<=limit : p[axis]>=0;
      for(let index=0; index<points.length; index++) {
        const a=points[index], b=points[(index+1)%points.length];
        if(inside(a)) next.push(a);
        if(inside(a)!==inside(b)) {
          const t=(limit-a[axis])/(b[axis]-a[axis]);
          next.push(a.map((v,i)=>v+(b[i]-v)*t));
        }
      }
      points=next;
    }
    return points;
  }

  function minimap(slots,width,height) {
    let inset=field.querySelector('.sc-mini');
    if (!inset) {
      inset=el('div','sc-mini',field);
      inset.title='北向上 · 点击或拖动可移动当前镜头';
      inset.innerHTML='<svg aria-hidden="true" viewBox="0 0 120 80"></svg><div></div>';
      const svg=inset.querySelector('svg');
      function move(event) {
        const input=pointerInput(svg,event);
        if(!input) return;
        const r=input.bounds;
        go([12*(event.clientX-r.x)/r.width,8*(event.clientY-r.y)/r.height],input);
      }
      svg.onpointerdown=e=>{
        if(e.button!==0 || !canInteract() || !startPointer(svg,e,'mini')) return;
        move(e);
      };
      svg.onpointermove=move;
      svg.onpointerup=svg.onpointercancel=svg.onlostpointercapture=finishPointer;
    }
    inset.style.width=(Math.min(Math.max(width/(slots.length===2?9:6),88),height*.41,177)+10)+'px';
    const cells=grid.cells.map(t=>`<rect x="${10*t.x}" y="${10*t.y}" width="10.25" height="10.25" fill="${t.seen?tileInk[t.terrain]:'#1b2d40'}" opacity="${t.seen && !t.live ? .48 : 1}"/>`).join('');
    const views=slots.map(slot=>{
      const c=cameras[slot], pt=c.pt;
      const corners=[[0,0],[pt.w,0],[pt.w,pt.h],[0,pt.h]].map(p=>xy(...pt.plane(...p)).map(a=>a*10));
      return `<g stroke="${slot==='A'?mint:'#ffe2a3'}" fill="none">
        <polygon points="${clipped(corners).join(' ')}" stroke-width="1.5" ${slot==='B'?'stroke-dasharray="4 2"':''}/>
        <path d="M-4 0h8M0-4v8" transform="translate(${10*c.at[0]} ${10*c.at[1]})"/></g>`;
    }).join('');
    const dots=grid.roster.map(o=>`<g data-mini="${o.id}" stroke="${ink}" stroke-width="1" transform="translate(${o.x*10} ${o.y*10})">
      ${sign(o,o.owner==='A'?3.4:4.6,o.owner==='A'?blue:coral)}</g>`).join('');
    const markup=cells+views+dots;
    if(inset.scMarkup!==markup) {
      inset.querySelector('svg').innerHTML=markup;
      inset.querySelector('div').innerHTML=`<span style="color:${mint}">━ 主</span><span>基面</span>`+(state.dual?'<span style="color:#ffe2a3">┄ 副</span>':'<span>北 ↑</span>');
      inset.scMarkup=markup;
    }
  }


  // Relation coordinates below are only layout pixels. There is no world grid,
  // inferred journey, moving marker, heading, or distance scale for FG-01.
  const glyph={
    W:'M2 23 12 6 18 15 22 10 30 23Z M6 16 11 15 13 18 17 14M7 26H25',
    F:'M2 18Q16-3 30 18M4 16V9M28 16V9M9 20Q16 7 23 20M2 23q4-2 8 0t8 0t8 0M7 27h15',
    S:'M5 8h15q8 0 8 5t-9 5H9q-5 0-5 4t4 4h16M11 12h6M21 22h5',
    G:'M4 25V7h4v4h4V7h8v4h4V7h4v18H4ZM12 25V19Q16 12 20 19V25M4 14h24',
    I:'M16 3 29 16 16 29 3 16Z M16 11l5 5-5 5-5-5Z'
  };
  function hasRouteNotes() {
    return state.route && Number.isFinite(state.travel?.short) && Number.isFinite(state.travel?.outer);
  }
  function drawFerry(pane,camera,w,h) {
    const brief=w<460, tight=w<360;
    pane.classList.toggle('sc-tiny',brief);
    const cx=w/2, cy=Math.round(h*.5+8), side=brief?40:Math.min(w*.145,142);
    const top=Math.max(70,Math.round(h*.225)), bottom=Math.min(h-39,h-top+16);
    const current=active===pane.dataset.lens;
    const coords={W:[side,cy],F:[cx,top],S:[cx,bottom],G:[w-side,cy],I:[w-side,h-36]};
    const enabled=hasRouteNotes();
    // Use the supplied note verbatim. A missing notice is not evidence of
    // current passage, a persistent blockade, or any earlier observation.
    const text=enabled && !state.q && typeof state.routeNote==='string' ? state.routeNote.trim() : '';
    const notice=text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
    const cut=notice && state.blocked==='blocked' && state.observer==='all';
    const activePath=route=>state.map.routes[route].includes(camera.at);
    const lines=['short','outer'].map(route=>{
      const near=route==='short', y=near?top:bottom;
      const d=`M${side} ${cy}Q${side+(cx-side)*.45} ${y} ${cx} ${y}T${w-side} ${cy}`;
      const focus=activePath(route);
      const brk=near&&cut;
      const color=brk?'#f6b684':focus?'#95c3ec':'#7295aa';
      return `<path d="${d}" fill="none" stroke="#071520" stroke-width="10"/>
        <path d="${d}" fill="none" stroke="${color}" stroke-width="${focus?3:2}" ${brk?'stroke-dasharray="10 6"':''}/>`;
    }).join('');
    const node=(id)=>{
      const [x,y]=coords[id];
      return `<button class="sc-ferry" data-node="${id}" data-center="${camera.at===id}"
        style="left:${x}px;top:${y}px" aria-pressed="${state.selected===id}" title="查${names[id]}">
        <svg viewBox="0 0 32 32" aria-hidden="true"><path stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"
        stroke-linecap="round" fill="none" d="${glyph[id]}"/></svg><b>${id}</b>${names[id]}</button>`;
    };
    const note=(id,x,y,body,detail)=>`<button class="sc-ferry" style="left:${x}px;top:${y}px"
        data-note="${id}" title="${detail}">${body}</button>`;
    const notes=enabled ? note('short',brief?54:Math.max(64,Math.min(cx-133,w*.235)),top,(brief?'近路 ':'近路 · ')+state.travel.short+' 秒','近路条件见路线表')+
      note('outer',brief?54:Math.max(64,Math.min(cx-133,w*.235)),bottom,(brief?'外路 ':'外路 · ')+state.travel.outer+' 秒','外路条件见路线表')+
      (notice?note('F',cx,cy,tight?notice.replace(' · ','<br>'):notice,'查渡口依据'):'') : '';
    const content=`<svg aria-hidden="true" class="sc-plot">${lines}</svg>
      <div class="sc-caption"><b class="${current?'':'sc-inactive'}">${pane.dataset.lens==='A'?'主镜':'副镜'} · ${names[camera.at]}</b>
        <span>路线示意 · 非实测位置</span></div>${nodeOrder.map(node).join('')}${notes}`;
    if(pane.ferry!==content || pane.querySelector('button:active')) {
      const focus=document.activeElement, key=focus?.dataset;
      const restore=pane.contains(focus) && (key.node ? `[data-node="${key.node}"]` : key.note ? `[data-note="${key.note}"]` : null);
      pane.ferry=content;
      pane.innerHTML=content;
      if(restore) (pane.querySelector(restore)||pane).focus({preventScroll:true});
    }
  }

  let state={}, handlers={}, grid=null, active='A', pan=false, field, legend;
  let cameras={}, lastKey='', gesture=null, choices=null, elements, observer;
  const unavailable=()=>state.gap || state.denied;
  const following=()=>cameras[active]?.follow || null;
  const byId=id=>grid?.roster.find(o=>o.id===id);
  const current=()=>cameras[active];
  // A pick and its candidate list belong to one projection and one lens.
  // Only a drag may change its own centre. Never replay an old pointer on a
  // new frame, even if the camera was moved away and then brought back.
  function cancelPending() {
    const pending=gesture, list=choices;
    gesture=choices=null;
    if(pending?.element.hasPointerCapture(pending.key)) pending.element.releasePointerCapture(pending.key);
    if(list) {
      const focused=list.menu.contains(document.activeElement);
      list.menu.remove();
      if(focused && list.element.isConnected) list.element.focus({preventScroll:true});
    }
  }
  function canInteract() {
    if(unavailable() || (handlers.check && !handlers.check())) {
      cancelPending();
      return false;
    }
    return true;
  }
  function stillCurrent(input) {
    if(!input || !grid || unavailable() || !input.element.isConnected ||
       input.element.closest('[hidden],[inert]') || document.querySelector('#dialog[open]') ||
       input.slot!==active || input.pan!==pan || input.record!==state) return false;
    const box=input.element.getBoundingClientRect(), start=input.bounds;
    const a=input.expected, b=current().pt;
    return start.x===box.x && start.y===box.y && start.width===box.width && start.height===box.height &&
      a.x===b.x && a.y===b.y && a.k===b.k && a.w===b.w && a.h===b.h;
  }
  function prunePending() {
    const input=gesture || choices;
    if(input && !stillCurrent(input)) cancelPending();
  }
  function startPointer(element,e,kind) {
    const extra=gesture && gesture.key!==e.pointerId;
    cancelPending();
    if(extra || !element.isConnected || !grid) return false;
    const pt=current().pt;
    const bounds=element.getBoundingClientRect();
    if(!bounds.width || !bounds.height) return false;
    if(e.isTrusted) element.setPointerCapture(e.pointerId);
    gesture={element,key:e.pointerId,x:e.clientX,y:e.clientY,kind,drag:false,
      slot:active,pan,pt,expected:pt,record:state,bounds};
    return true;
  }
  function pointerInput(element,e) {
    if(gesture?.element!==element || gesture.key!==e.pointerId || !canInteract()) return null;
    prunePending();
    return gesture;
  }
  function finishPointer(e) {
    if(gesture?.element===e.currentTarget && gesture.key===e.pointerId) cancelPending();
  }
  function changed(drag) {
    if(!drag || drag!==gesture) cancelPending();
    redraw(drag);
    handlers.camera?.();
  }
  function choose(slot,commit=true) {
    if(unavailable() || (slot==='B' && !state.dual)) return;
    active=slot;
    if(commit) changed();
  }
  function go(at,drag) {
    if(unavailable()) return;
    const c=current();
    if(grid) {
      if(!Array.isArray(at) || at.length!==2 || !at.every(Number.isFinite)) return;
      const [x,y]=at;
      if(!valid(x,y) && (x<0||x>12||y<0||y>8))
        handlers.notify?.('已到'+(x<0?'西':x>12?'东':y<0?'北':'南')+'边界');
      c.at=[constrain(x,12),constrain(y,8)];
    } else {
      if(!nodeOrder.includes(at)) return;
      c.at=at;
    }
    if(c.follow) handlers.notify?.('已停止跟随');
    c.follow=null;
    changed(drag);
  }
  function center(id=state.selected) {
    if(!canInteract()) return;
    if(!grid) return go(id);
    if(Array.isArray(id)) {
      if(grid.at(...id)?.seen) go(id.map(n=>n+.5));
    } else if(byId(id)) go(byId(id).xy);
  }
  function follow(id=state.selected) {
    if(!canInteract() || !grid) return;
    if(following() && (!id || following()===id)) current().follow=null;
    else if(byId(id)) {
      current().follow=id;
      current().at=byId(id).xy.slice();
      pan=false;
    } else return handlers.notify('请先选择现见对象');
    changed();
    handlers.notify(following()?'正在跟随'+kindName[byId(id).kind]:'已停止跟随');
  }
  function zoom(step,point) {
    if(!grid || unavailable()) return;
    const c=current(), p=c.pt;
    const next=levels[constrain(levels.indexOf(c.zoom)+step,levels.length-1)];
    c.zoom=next;
    if(!point || c.follow) return changed();
    const [px,py]=p.plane(...point), k=next*Math.min(p.w/1120,p.h/608);
    go(xy(px-(point[0]-p.w/2)/k,py-(point[1]-p.h/2)/k));
  }

  // Match the exact principal surfaces in media.md. No shadows, roof overhang,
  // label or tool participates in the entity test.
  function pick(input) {
    const {element:pane,pt,bounds}=input;
    const [u,v]=pt.plane(input.x-bounds.x,input.y-bounds.y);
    const hits=grid.roster.filter(o=>{
      const x=Math.abs(u-o.foot[0]), y=v-o.foot[1];
      if(pt.k*104<40) {
        const a=x*pt.k, b=Math.abs(y*pt.k+7);
        return o.owner==='A' ? a*a+b*b<=49 : a+b<=8;
      }
      if(o.building) return x+2*Math.abs(y)<=34;
      return y>=-31 && y<=-10 && x<=9-(y<=-18 ? (-18-y)*3/13 : (y+18)*3/8);
    }).reverse();
    if(hits.length>1) {
      handlers.pause();
      if(!stillCurrent(input)) return;
      const options=el('div','sc-choices',pane);
      choices={...input,menu:options};
      for(const o of hits) {
        const button=el('button','',options);
        button.textContent=kindName[o.kind]+' '+o.id;
        button.onclick=()=>{
          if(choices?.menu!==options || !options.isConnected || !canInteract()) return;
          const eligible=stillCurrent(choices) && byId(o.id);
          cancelPending();
          if(eligible) handlers.select(o.id);
        };
      }
      options.firstChild.focus({preventScroll:true});
    } else if(hits.length) handlers.select(hits[0].id);
    else {
      const t=hitTile(u,v);
      if(t?.seen) handlers.tile({x:t.x,y:t.y});
      else handlers.notify(t?'未探索，保留原选择':'画幅外，保留原选择');
    }
  }
  function attach(slot) {
    const pane=el('div','',field);
    pane.dataset.lens=slot;
    pane.setAttribute('role','group');
    pane.tabIndex=0;
    pane.onkeydown=e=>{
      if(!canInteract() || !pane.isConnected) return;
      if(e.key==='Escape' && (pan || choices || gesture)) {
        pan=false;
        cancelPending();
        redraw();
        pane.focus();
        e.stopPropagation();
        return;
      }
      const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
      if(!delta || e.altKey || e.ctrlKey || e.metaKey) return;
      e.preventDefault();
      e.stopPropagation();
      choose(slot,false);
      const at=current().at;
      if(grid) go(at.map((n,i)=>n+delta[i]));
      else go(nodeOrder[constrain(nodeOrder.indexOf(at)+delta[0]+delta[1],4)]);
    };
    pane.onclick=e=>{
      if(grid || !canInteract() || !pane.isConnected) return;
      const {node,note}=e.target.closest('button')?.dataset || {};
      choose(slot,false);
      if(node) handlers.select(node);
      else { changed(); if(note && hasRouteNotes()) handlers.layer(); }
    };
    pane.onwheel=e=>{
      if(!grid || e.ctrlKey || e.metaKey || e.deltaY===0 || !canInteract() || !pane.isConnected) return;
      e.preventDefault();
      const b=pane.getBoundingClientRect();
      choose(slot,false);
      zoom(e.deltaY<0?1:-1,[e.clientX-b.x,e.clientY-b.y]);
    };
    pane.onpointerdown=e=>{
      if(e.button!==0 || !canInteract() || !pane.isConnected || !grid || e.target.closest('.sc-choices')) return;
      choose(slot,false);
      redraw();
      startPointer(pane,e,pan?'pan':'pick');
    };
    pane.onpointermove=e=>{
      const input=pointerInput(pane,e);
      if(!input) return;
      const {x,y,pt}=input;
      const dx=e.clientX-x,dy=e.clientY-y;
      if(Math.hypot(dx,dy)>4) input.drag=true;
      if(input.drag && input.kind==='pan') go(xy(...pt.plane(pt.w/2-dx,pt.h/2-dy)),input);
    };
    pane.onpointerup=e=>{
      const input=pointerInput(pane,e);
      if(!input) return;
      gesture=null;
      if(input.kind==='pick' && !input.drag && Math.hypot(e.clientX-input.x,e.clientY-input.y)<=4) pick(input);
      handlers.camera?.();
    };
    pane.onpointercancel=pane.onlostpointercapture=finishPointer;
    return pane;
  }

  function refreshTools() {
    const c=current(), followable=!!byId(state.selected), locked=unavailable();
    const focused=document.activeElement;
    for(const [name,button] of Object.entries(elements)) {
      const toggle={main:active==='A',second:active==='B',pan,follow:!!following()};
      if(name in toggle) button.setAttribute('aria-pressed',!locked && toggle[name]);
      button.hidden=name==='second'?!state.dual:name!=='main'&&!grid;
      button.disabled=!!locked || (name==='follow' && !followable && !following()) ||
        (name==='zoomIn' && c.zoom===8) || (name==='zoomOut' && c.zoom===1);
      if(name==='follow') {
        const title=following()?'停止跟随':'跟随';
        button.title=title;
        button.setAttribute('aria-label',title);
        button.querySelector('span').textContent=title;
      }
    }
    // At a zoom limit the active control becomes disabled and the browser
    // would drop keyboard focus onto the page. Keep it on the usable inverse.
    if (grid && !locked) {
      if (focused===elements.zoomIn && focused.disabled) elements.zoomOut.focus();
      else if (focused===elements.zoomOut && focused.disabled) elements.zoomIn.focus();
    }
    $('#cameraHint').textContent=locked?'暂无画面':pan?'拖动地图':(grid?'自由观察':'区域关系');
  }
  function redraw(drag) {
    refreshTools();
    if(unavailable()) return;
    const width=field.clientWidth, h=field.clientHeight;
    if(!width || !h) { cancelPending(); return; }
    const slots=state.dual?['A','B']:['A'];
    const wide=state.dual && width>=800;
    const shown=wide?slots:[active];
    const w=wide?(width-16)/2:width;
    for(const pane of field.querySelectorAll('[data-lens]')) {
      if(!shown.includes(pane.dataset.lens)) pane.remove();
    }
    for(const slot of slots) {
      const c=cameras[slot];
      if(grid) c.pt=cameraTransform(c,w,h);
      if(!shown.includes(slot)) continue;
      const pane=field.querySelector(`[data-lens="${slot}"]`) || attach(slot);
      pane.classList.toggle('sc-active',wide && slot===active);
      pane.classList.toggle('sc-pan',pan);
      pane.style.order=slot==='A'?'0':'1';
      pane.dataset.center=String(c.at);
      pane.dataset.zoom=c.zoom;
      pane.dataset.follow=c.follow||'';
      pane.setAttribute('aria-label',(slot==='A'?'主镜':'副镜')+(active===slot?'，当前镜':'')+
        (grid?'，方向键移动，缩放 '+c.zoom+' 倍':'，方向键切换区域，查看'+names[c.at]));
      if(grid) drawMarsh(pane,c,w,h);
      else drawFerry(pane,c,w,h);
    }
    if(drag && drag===gesture) drag.expected=current().pt;
    prunePending();
    const tight=width<515;
    if(grid) {
      minimap(slots,width,h);
      const o=byId(state.selected);
      const selected=o?'选中 · '+kindName[o.kind]+' '+o.id:state.cell?'选格 ['+state.cell+']':'';
      const coverage=state.observer==='all'?'全图':'<i style="background:#899658"></i>现见<i style="background:repeating-linear-gradient(-45deg,#7395a4 0 1px,#23364a 1px 4px)"></i>已探<i style="background:#1b2d40"></i>未探';
      legend.innerHTML=`<span>${coverage}</span>${tight?'':'<span>原创示意 · 点选对象或地格</span>'}<strong>${selected}</strong>`;
    } else {
      const hint=hasRouteNotes()?'点标注查依据':state.route?'图层 → 查路线依据':'连线仅表示路线关系';
      legend.innerHTML=`<span>${hint}</span>${tight?'':'<span>点节点查看区域记录</span>'}<strong>${state.selected==='reserve'?'选中 · 回援编队':names[state.selected]?'选中 · '+names[state.selected]:''}</strong>`;
    }
  }
  function init() {
    const sheet=el('style','',document.head);
    sheet.textContent=style;
    field=el('div','sc-field',$('#scene'));
    legend=el('div','sc-key',$('#scene'));
    elements={};
    const tools={
      main:()=>choose('A'),second:()=>choose('B'),
      zoomIn:()=>zoom(1),zoomOut:()=>zoom(-1),
      reset:()=>{current().zoom=1;go(grid?[6,4]:'W');},
      follow:()=>follow(following()||state.selected),
      pan:()=>{pan=!pan;redraw();handlers.notify(pan?'拖动地图可平移，退出平移后可点选':'可点选对象或地格');}
    };
    for(const button of document.querySelectorAll('[data-scene]')) {
      const name=button.dataset.scene;
      elements[name]=button;
      button.onclick=()=>{
        if(!canInteract() || button.hidden || button.disabled) return;
        cancelPending();
        tools[name]();
      };
    }
    observer=new ResizeObserver(()=>{ if(canInteract()) redraw(); });
    observer.observe(field);
    window.addEventListener('blur',cancelPending);
    window.addEventListener('resize',cancelPending);
    window.addEventListener('scroll',prunePending,true);
    document.addEventListener('visibilitychange',()=>{ if(document.hidden) cancelPending(); });
  }
  // A slow display can skip the last visible pose before loss. Only a
  // continuous forward update can carry that pose into the camera centre.
  // The projected historical row never becomes a live object or a new target.
  function finalVisiblePosition(prev,id) {
    if (state.forward!==true || !prev.objects[id] || state.objects[id]) return;
    const row=state.lastSeen?.[id];
    if (!row || !Number.isSafeInteger(row.at_ms) || !Number.isSafeInteger(row.prefix) || row.prefix<0) return;
    // A pose can project to prefix zero if no event at that time was granted.
    // The incoming pose may then coincide with the previous public boundary.
    const afterStart=row.at_ms>prev.ms || (row.at_ms===prev.ms && row.prefix>=prev.prefix);
    const beforeEnd=row.at_ms<state.ms || (row.at_ms===state.ms && row.prefix<state.prefix);
    const point=row.xy;
    if (!afterStart || !beforeEnd || !Array.isArray(point) || point.length!==2 || !point.every(Number.isFinite)) return;
    // S1 uses static visibility columns. Only accept coordinates from cells
    // the same view can observe. A missing or stale row leaves the lens still.
    if (grid.at(Math.floor(point[0]),Math.floor(point[1]))?.live) return point.slice();
  }

  function render(data,actions) {
    if(!field) init();
    else if(!field.isConnected) $('#scene').append(field,legend);
    const prev=state;
    state=data;
    handlers=actions||{};
    const key=[state.reset,state.sample,state.observer,!!state.gap,!!state.denied,!!state.q].join('/');
    // Continuous playback may advance behind a manual pan. A selection
    // must never survive a new snapshot, layout or permission boundary.
    if(gesture && gesture.kind!=='pick' && data.forward && key===lastKey && data.dual===prev.dual)
      gesture.record=state;
    else cancelPending();
    if(key!==lastKey) {
      lastKey=key;
      field.replaceChildren();
      legend.replaceChildren();
      active='A';
      pan=false;
      grid=null;
      const sg=state.sample==='SG';
      cameras={
        A:{at:sg?(state.observer==='U'?[4.5,3.5]:[6,4]):'W',zoom:1,follow:null},
        B:{at:sg?(state.observer==='V'?[9.5,2.5]:[2.5,2.5]):'F',zoom:1,follow:null}
      };
      if(state.gap && !state.denied) el('div','sc-gap',field).textContent='4.000–5.000 秒缺窗，当前画面未知';
    }
    let stopped=false;
    if(!unavailable() && state.sample==='SG') {
      // A renewed grant can change the projected map without changing any
      // object. Picking and ground art must come from the same projection.
      const mapKey=JSON.stringify(state.map), actors=JSON.stringify(state.objects);
      if(!grid || grid.mapKey!==mapKey || grid.actors!==actors) {
        if(grid && grid.mapKey!==mapKey) cancelPending();
        grid=project(state);
        grid.mapKey=mapKey;
        grid.actors=actors;
      }
      for (const c of Object.values(cameras)) if (c.follow) {
        const obj=byId(c.follow);
        if (obj) c.at=obj.xy.slice();
        else {
          c.at=finalVisiblePosition(prev,c.follow) ?? c.at;
          c.follow=null;
          stopped=true;
        }
      }
    }
    if(!state.dual){ active='A'; stopped ||= !!cameras.B.follow; cameras.B.follow=null; }
    redraw();
    if(stopped) handlers.notify?.('已停止跟随');
  }
  window.ReplayScene={render,center,follow,following};
})();

