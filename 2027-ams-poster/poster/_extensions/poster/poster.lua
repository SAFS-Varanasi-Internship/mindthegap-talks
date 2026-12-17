-- Turns the poster markup used in poster.qmd into Typst:
--   ::: {.block title="Methods"}     a titled box; add .highlight for an accent box
--   ::: {.colbreak}                   start the next column
--   ::: {#refs}                       where the bibliography goes
--   ![Caption](figures/x.png){script="scripts/x.py"}
--                                     adds a "Code:" link to the script in the caption

local code_base_url = ""
local bibliography = {}
local bibliography_style = nil

local function typst_escape(s)
  return (s:gsub("([%#%$%*_@<>%[%]\\`~])", "\\%1"))
end

local function get_meta(meta)
  if meta["code-base-url"] then
    code_base_url = pandoc.utils.stringify(meta["code-base-url"])
  end
  local bib = meta.bibliography
  if bib then
    if bib.t == "MetaList" or pandoc.utils.type(bib) == "List" then
      for _, b in ipairs(bib) do
        table.insert(bibliography, pandoc.utils.stringify(b))
      end
    else
      table.insert(bibliography, pandoc.utils.stringify(bib))
    end
  end
  if meta["bibliographystyle"] then
    bibliography_style = pandoc.utils.stringify(meta["bibliographystyle"])
  end
  -- A file path must reach Typst as written, without Markdown escaping (qr\_code.svg).
  if meta.qr then
    meta.qr = pandoc.MetaInlines({ pandoc.RawInline("typst", pandoc.utils.stringify(meta.qr)) })
  end
  return meta
end

local function bibliography_block()
  if #bibliography == 0 then
    return pandoc.Blocks({})
  end
  local files = {}
  for _, b in ipairs(bibliography) do
    table.insert(files, '"' .. b .. '"')
  end
  local args = "(" .. table.concat(files, ", ") .. ",), title: none"
  if bibliography_style then
    args = args .. ', style: "' .. bibliography_style .. '"'
  end
  return pandoc.Blocks({
    pandoc.RawBlock("typst", "#[\n#set text(size: 0.75em)\n#bibliography(" .. args .. ")\n]"),
  })
end

-- [phrase]{.hl} and [reading note]{.note} inside text.
local function Span(span)
  for _, cls in ipairs({ "hl", "note", "temp" }) do
    if span.classes:includes(cls) then
      local out = pandoc.Inlines({ pandoc.RawInline("typst", "#" .. cls .. "[") })
      out:extend(span.content)
      out:insert(pandoc.RawInline("typst", "]"))
      return out
    end
  end
end

-- Wrap a div's content in a call to a Typst function from typst-template.typ.
local function wrap(fn, raw_args, content)
  -- raw_args may contain nils (absent attributes); keep only the strings.
  local args = {}
  for i = 1, 6 do
    if raw_args[i] then table.insert(args, raw_args[i]) end
  end
  local blocks = pandoc.Blocks({
    pandoc.RawBlock("typst", "#" .. fn .. "(" .. table.concat(args, ", ") .. ")["),
  })
  blocks:extend(content)
  blocks:insert(pandoc.RawBlock("typst", "]"))
  return blocks
end

-- An attribute value as Typst content. Titles are parsed as Markdown so
-- that **bold** and [phrase]{.hl} work inside them.
local function str_arg(div, key, name)
  local v = div.attributes[key]
  if not v then return nil end
  local doc = pandoc.read(v, "markdown")
  doc = doc:walk({ Span = Span })
  local typ = pandoc.write(doc, "typst"):gsub("%s+$", "")
  return (name or key) .. ": [" .. typ .. "]"
end

local function Div(div)
  -- ::: {.row widths="14,24,26"} with ::: {.col} children: a grid of columns.
  if div.classes:includes("row") then
    local widths = {}
    for w in (div.attributes.widths or ""):gmatch("[^,%s]+") do
      table.insert(widths, w .. "fr")
    end
    local cols = {}
    for _, b in ipairs(div.content) do
      if b.t == "Div" and b.classes:includes("col") then
        table.insert(cols, b)
      end
    end
    if #widths == 0 then
      for _ = 1, #cols do table.insert(widths, "1fr") end
    end
    local gutter = div.attributes.gutter or "0.9in"
    local out = pandoc.Blocks({
      pandoc.RawBlock("typst", "#grid(columns: (" .. table.concat(widths, ", ") .. ",), column-gutter: " .. gutter .. ","),
    })
    for _, c in ipairs(cols) do
      out:insert(pandoc.RawBlock("typst", "["))
      out:extend(c.content)
      out:insert(pandoc.RawBlock("typst", "],"))
    end
    out:insert(pandoc.RawBlock("typst", ")"))
    return out
  end
  if div.classes:includes("section") then
    local stage = div.attributes.stage and ('stage: "' .. div.attributes.stage .. '"') or nil
    return wrap("poster-section", { str_arg(div, "kicker"), str_arg(div, "title"), stage }, div.content)
  end
  if div.classes:includes("panel") then
    return wrap("poster-panel-box", { str_arg(div, "title") }, div.content)
  end
  if div.classes:includes("result") then
    return wrap("poster-result", {}, div.content)
  end
  if div.classes:includes("stage") then
    local status = div.attributes.status and ('status: "' .. div.attributes.status .. '"') or nil
    local num = div.attributes.num and ('num: "' .. div.attributes.num .. '"') or nil
    return wrap("poster-stage", { num, str_arg(div, "title"), str_arg(div, "tools"), status }, div.content)
  end
  if div.classes:includes("spacer") then
    return pandoc.RawBlock("typst", "#v(1fr)")
  end
  if div.classes:includes("placeholder") then
    return wrap("poster-placeholder", { "height: " .. (div.attributes.height or "6in") }, div.content)
  end
  if div.classes:includes("status") then
    return wrap("poster-status", { 'color: "' .. (div.attributes.color or "blue") .. '"', str_arg(div, "title") }, div.content)
  end
  if div.identifier == "refs" then
    return bibliography_block()
  end
  if div.classes:includes("colbreak") then
    return pandoc.RawBlock("typst", "#colbreak()")
  end
  if div.classes:includes("block") then
    local args = {}
    if div.attributes.title then
      table.insert(args, "title: [" .. typst_escape(div.attributes.title) .. "]")
    end
    if div.classes:includes("highlight") then
      table.insert(args, "highlight: true")
    end
    local blocks = pandoc.Blocks({
      pandoc.RawBlock("typst", "#poster-block(" .. table.concat(args, ", ") .. ")["),
    })
    blocks:extend(div.content)
    blocks:insert(pandoc.RawBlock("typst", "]"))
    return blocks
  end
end

local function Figure(fig)
  local script = nil
  fig.content:walk({
    Image = function(img)
      script = script or img.attributes.script
    end,
  })
  if not script then
    return nil
  end
  local link = pandoc.Link(script, code_base_url .. script)
  local caption = fig.caption.long
  local addition = { pandoc.Space(), pandoc.Str("Code:"), pandoc.Space(), link }
  if #caption > 0 and caption[#caption].content then
    caption[#caption].content:extend(addition)
  else
    caption:insert(pandoc.Plain(addition))
  end
  fig.caption.long = caption
  return fig
end

return {
  { Meta = get_meta },
  { Div = Div, Figure = Figure, Span = Span },
}
