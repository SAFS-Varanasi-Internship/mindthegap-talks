// Poster layout, "design A" (after the Nowak et al. HClimRep-Ocean AGU26
// poster Eli picked as a poster template; see AGENTS.md):
// a short navy title bar with headline numbers, white body,
// one accent blue, small all-caps kickers over claim headings, and a bottom
// band split into "Not solved yet / Next / Code".
//
// Forked from eeholmes/quarto-talk-template _extensions/poster (2026-12-17).
// The original `.block` / `.colbreak` markup still works.

#let poster-primary = rgb("#14294a")   // title bar, headings
#let poster-accent = rgb("#1f6fd1")    // the one accent: highlights, "our model"
#let poster-muted = rgb("#5b6675")     // reading notes, captions
#let poster-panel = rgb("#eef2f7")     // pale panels
#let poster-red = rgb("#c0392b")       // "not solved yet" only
#let poster-background = white

// One color per pipeline stage (Okabe-Ito, colorblind-safe), so each lesson
// can be matched to the stage whose problem it solves.
#let stage-colors = (
  "1": rgb("#56B4E9"), "2": rgb("#E69F00"), "3": rgb("#009E73"), "4": rgb("#D55E00"),
  "5": rgb("#CC79A7"), "6": rgb("#0072B2"), "7": rgb("#999999"),
)
#let stage-color(n) = stage-colors.at(n, default: poster-accent)
#let stage-badge(n, size: 0.42in) = box(baseline: 20%, circle(radius: size / 2, fill: stage-color(n),
  align(center + horizon, text(fill: white, weight: "bold", size: size * 0.62, n))))

// ---- inline pieces -------------------------------------------------------

// [text]{.hl}: the highlighted phrase in a claim heading or caption.
#let hl(body) = text(fill: poster-accent, weight: "bold", body)

// [text]{.note}: gray "how to read this" line.
#let note(body) = text(fill: poster-muted, size: 0.78em, body)

// [TEMP · talk p. 10]{.temp}: marks a stand-in figure that must be replaced before printing.
#let temp(body) = text(fill: poster-red, size: 0.62em, weight: "bold", body)

// ---- blocks --------------------------------------------------------------

// ::: {.section kicker="HOW IT WORKS" title="Claim heading"}
#let poster-section(kicker: none, title: none, stage: none, body) = {
  let rule-color = if stage != none { stage-color(stage) } else { poster-primary }
  let kick-color = if stage != none { stage-color(stage).darken(25%) } else { poster-accent }
  block(width: 100%, breakable: false, below: 0.7in)[
    #if kicker != none or stage != none {
      block(below: 0.12in)[
        #if stage != none { stage-badge(stage) ; h(0.15in) }
        #text(size: 0.62em, weight: "bold", tracking: 0.12em, fill: kick-color,
          upper(if stage != none and kicker != none [Stage #stage · #kicker] else if stage != none [Stage #stage] else { kicker }))
      ]
    }
    #if title != none {
      block(below: 0.12in, text(size: 1.45em, weight: "bold", fill: poster-primary, title))
      block(below: 0.3in, line(length: 100%, stroke: (if stage != none { 6pt } else { 2.5pt }) + rule-color))
    }
    #body
  ]
}

// ::: {.panel}  pale box ("Why it matters")
#let poster-panel-box(title: none, body) = block(
  width: 100%,
  breakable: false,
  fill: poster-panel,
  radius: 10pt,
  inset: (x: 0.4in, y: 0.35in),
  below: 0.7in,
)[
  #if title != none { block(below: 0.2in, text(size: 1.2em, weight: "bold", fill: poster-accent, title)) }
  #body
]

// ::: {.result}  solid accent box that ends a flow
#let poster-result(body) = block(
  width: 100%,
  breakable: false,
  fill: poster-accent,
  radius: 10pt,
  inset: (x: 0.4in, y: 0.3in),
  below: 0.5in,
)[
  #set text(fill: white, weight: "bold")
  #body
]

// ::: {.stage num="1" title="Data access" tools="..." status="done|partial|todo"}
// One step of the pipeline: what it is on the left, why it is hard on the right.
#let poster-stage(num: none, title: none, tools: none, status: "done", body) = {
  let dashed = status == "todo"
  let edge = if dashed { (paint: poster-muted, thickness: 3pt, dash: "dashed") } else { (left: 18pt + stage-color(num), rest: 3pt + poster-primary) }
  let head-fill = if dashed { white } else { poster-primary }
  let head-text = if dashed { poster-muted } else { white }
  block(width: 100%, breakable: false, below: 0in)[
    #grid(
      columns: (0.42fr, 0.58fr),
      column-gutter: 0.35in,
      align: (left + horizon, left + horizon),
      block(
        width: 100%,
        fill: head-fill,
        stroke: edge,
        radius: 10pt,
        inset: (x: 0.3in, y: 0.25in),
      )[
        #set text(fill: head-text)
        #text(size: 1.05em, weight: "bold")[#if num != none { stage-badge(num) ; h(0.15in) }#title]
        #if status == "partial" [ #text(size: 0.7em, fill: rgb("#ffd479"), weight: "bold")[(in progress)]]
        #if status == "todo" [ #text(size: 0.7em, weight: "bold")[(in progress)]]
        #if tools != none { block(above: 0.12in, text(size: 0.72em, tools)) }
      ],
      block(width: 100%, inset: (y: 0.1in))[
        #set text(size: 0.95em)
        #body
      ],
    )
  ]
  // connector to the next stage (none after an unfinished last stage)
  if not dashed { block(width: 100%, below: 0in, above: 0in, inset: (left: 0.9in, y: 0.04in),
    text(size: 1.1em, fill: poster-primary, sym.arrow.b)) }
}

// ::: {.placeholder height="8in"}  a gray box standing in for a figure not yet drawn
#let poster-placeholder(height: 6in, body) = block(
  width: 100%,
  height: height,
  breakable: false,
  fill: rgb("#f4f4f4"),
  stroke: (paint: rgb("#b0b0b0"), thickness: 2pt, dash: "dashed"),
  radius: 8pt,
  inset: 0.4in,
  below: 0.3in,
)[
  #set text(fill: poster-muted, size: 0.8em)
  #align(center + horizon, body)
]

// ::: {.status color="red" title="Not solved yet"}  bottom-band column
#let poster-status(color: "blue", title: none, body) = {
  let c = if color == "red" { poster-red } else if color == "gray" { poster-muted } else { poster-accent }
  block(width: 100%, breakable: false)[
    #block(below: 0.2in)[#box(circle(radius: 0.13in, fill: c)) #h(0.15in) #text(size: 1.1em, weight: "bold", fill: poster-primary, title)]
    #set text(size: 0.8em)
    #body
  ]
}

// Old template block, kept so `.block` still renders.
#let poster-block(title: none, highlight: false, body) = poster-section(title: title, body)

// ---- page ----------------------------------------------------------------

#let poster(
  title: none,
  subtitle: none,
  kicker: none,
  authors: (),
  affiliations: (),
  stats: (),
  qr: none,
  qr-caption: none,
  footer: none,
  ncols: 3,
  width: 68in,
  height: 42in,
  // Bundled Roboto only: render with TYPST_IGNORE_SYSTEM_FONTS=true (see Makefile),
  // because the hub registers Roboto *Condensed* files under the family "Roboto".
  font: ("Roboto", "Libertinus Serif"),
  fontsize: 30pt,
  doc,
) = {
  set page(
    width: width,
    height: height,
    margin: (x: 1in, top: 0.7in, bottom: 1.0in),
    fill: poster-background,
    numbering: none,
    footer: if footer != none {
      set text(size: 0.62em, fill: poster-muted)
      footer
    },
  )
  set text(font: font, size: fontsize, stretch: 100%, fill: rgb("#1c1c1c"),
    top-edge: "ascender", bottom-edge: "descender")
  show raw.where(block: true): it => block(
    width: 100%, fill: poster-panel, radius: 8pt, inset: (x: 0.35in, y: 0.3in), below: 0.3in,
    text(size: 0.78em, it))
  set par(leading: 0.3em, spacing: 0.7em)
  set list(indent: 0.2em, marker: text(fill: poster-accent, sym.triangle.filled.r))
  show heading: set text(fill: poster-primary)
  show figure.caption: set text(size: 0.85em, weight: "bold", fill: poster-primary)
  show figure: set block(below: 0.15in)
  set figure(numbering: none, gap: 0.2in)
  show link: set text(fill: poster-accent)

  let affil-number(id) = {
    let i = affiliations.position(a => a.id == id)
    if i == none { "?" } else { str(i + 1) }
  }
  let author-line = authors
    .map(a => [#a.name#super(a.affiliations.map(affil-number).join(","))])
    .join(", ")
  let affil-line = affiliations
    .enumerate()
    .map(((i, a)) => [#super(str(i + 1))#a.name])
    .join([ · ])

  // Title bar: at most ~10% of the height (Eli's rule after AGU26).
  block(
    width: 100%,
    fill: poster-primary,
    radius: 10pt,
    inset: (x: 0.6in, y: 0.4in),
    below: 0.6in,
  )[
    #set text(fill: white)
    #grid(
      columns: (1fr, auto, auto),
      column-gutter: 0.8in,
      align: (left + horizon, left + horizon, center + horizon),
      [
        #if kicker != none { block(below: 0.25in, text(size: 0.8em, weight: "bold", tracking: 0.08em, fill: rgb("#8fb8ff"), upper(kicker))) }
        #block(above: 0in, below: 0.15in, text(size: 1.95em, weight: "bold", title))
        #if subtitle != none { block(below: 0.2in, text(size: 1.05em, subtitle)) }
        #text(size: 1.0em, author-line)
        #block(above: 0.12in, text(size: 0.68em, fill: rgb("#c9d6ea"), affil-line))
      ],
      if stats.len() > 0 {
        grid(
          columns: (auto, 5.8in),
          column-gutter: 0.35in,
          row-gutter: 0.22in,
          align: (right + horizon, left + horizon),
          ..stats.map(s => (
            [#text(size: 2.1em, weight: "bold", s.value)#text(size: 0.9em, weight: "bold", s.at("unit", default: ""))],
            text(size: 0.68em, s.text),
          )).flatten()
        )
      },
      if qr != none {
        box(fill: white, inset: 0.12in, radius: 6pt, image(qr, width: 2.5in))
        if qr-caption != none { block(above: 0.1in, text(size: 0.55em, qr-caption)) }
      },
    )
  ]

  doc
}
