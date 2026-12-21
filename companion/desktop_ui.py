"""DeckVault Desktop & Web Studio UI (Flush Dark Matte OLED + VLC-grade Video Player & Cut/Crop Studio)."""

DESKTOP_APP_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>
<title>DeckVault</title>
<script src="/lumen/icons.js"></script>
<style>
  @font-face{font-family:"Geist";font-style:normal;font-weight:100 900;font-display:swap;src:url("/lumen/fonts/geist-latin-wght-normal.woff2") format("woff2")}
  @font-face{font-family:"Geist";font-style:normal;font-weight:100 900;font-display:swap;src:url("/lumen/fonts/geist-latin-ext-wght-normal.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
  @font-face{font-family:"Geist Mono";font-style:normal;font-weight:100 900;font-display:swap;src:url("/lumen/fonts/geist-mono-latin-wght-normal.woff2") format("woff2")}
  @font-face{font-family:"Geist Mono";font-style:normal;font-weight:100 900;font-display:swap;src:url("/lumen/fonts/geist-mono-latin-ext-wght-normal.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
  :root{
    --bg:#000000; --panel:#0a0b0e; --card:#101116; --elev:#141418; --high:#262830;
    --border:#23242c; --border-strong:#3f3f48; --text:#ffffff; --muted:#92949f;
    --primary:#ffffff; --on-primary:#000000; --primary-container:#262830; --on-primary-container:#ffffff;
    --secondary:#bbbcc7; --secondary-container:#17171c; --tertiary:#b7ccff;
    --success:#77d6af; --warn:#ffb267; --danger:#ff858c;
    --ui-radius:14px; --glow-strength:0; --ui-font:"Geist","Segoe UI Variable","Segoe UI",Inter,-apple-system,sans-serif; --mono-font:"Geist Mono","Cascadia Code",Consolas,monospace; --ambient-bg:none;
  }
  body.is-lumen{--mono-font:"Geist Mono","Cascadia Code",Consolas,monospace}
  body.is-lumen .badge,body.is-lumen .sb-time,body.is-lumen .title-pill{font-family:var(--mono-font);font-variant-numeric:tabular-nums}
  body.is-lumen .brand-dot{background:#fafafd;box-shadow:none;border-radius:3px}
  body.is-lumen .pill-btn.primary{background:var(--primary);color:var(--on-primary);border-color:transparent;font-weight:650}
  body.is-lumen .pill-btn:hover:not(:disabled){border-color:var(--border-strong);background:var(--elev)}
  body.is-lumen .pill-btn.primary:hover:not(:disabled){filter:brightness(1.08);border-color:transparent}
  body.is-lumen .chip.active{background:var(--primary);color:var(--on-primary);border-color:transparent;font-weight:650}
  body.is-lumen .rail-btn.active{background:var(--high);color:var(--text)}
  body.is-lumen .media-card:hover{border-color:var(--border-strong)}
  body.is-lumen .media-card.selected{border-color:var(--primary);box-shadow:0 0 0 1px var(--primary)}
  body.is-lumen .crumb.last{background:var(--elev);color:var(--text)}
  body.is-lumen .input{background:var(--elev);border-color:var(--border);border-radius:10px}
  body.is-lumen .input:focus{border-color:var(--border-strong)}
  body.is-lumen .titlebar{background:var(--panel);border-bottom-color:var(--border)}
  body.is-lumen .drive-card{border-color:var(--border);border-radius:14px}
  body.is-lumen .drive-card:hover{border-color:var(--border-strong)}
  body.is-lumen .section-card{background:var(--card);border-color:var(--border);border-radius:16px}
  body.is-lumen .dialog{border-color:var(--border-strong);border-radius:20px}
  body.is-lumen.lumen-accented .lumen-hero{background:linear-gradient(125deg,color-mix(in srgb,var(--primary) 18%,#111218) 0%,#0d0e12 58%,color-mix(in srgb,var(--secondary) 14%,#101116) 100%)}
  body.is-lumen.lumen-accented .lu-nav-item.active{background:color-mix(in srgb,var(--primary) 18%,var(--high));color:var(--text);border-color:color-mix(in srgb,var(--primary) 34%,transparent)}
  body.is-lumen.lumen-accented .lumen-seg button.active,body.is-lumen.lumen-accented .lumen-style-seg button.active{background:var(--primary);color:var(--on-primary)}
  body.is-lumen.lumen-accented .lumen-stat-card.active{border-color:var(--primary)}
  body.is-lumen.lumen-accented .lumen-stat-bar>div{background:var(--primary)}
  body.is-lumen.lumen-accented .lu-nav-dot{background:var(--primary)}
  body.is-lumen.has-glow .lumen-upload-btn{box-shadow:0 0 calc(16px * var(--glow-strength)) color-mix(in srgb,var(--primary) 42%,transparent)}
  body.is-lumen.has-glow .pill-btn.primary{box-shadow:0 0 calc(16px * var(--glow-strength)) color-mix(in srgb,var(--primary) 42%,transparent)}
  body.surf-lumen-studio .pill-btn,body.surf-lumen-studio .chip{border-radius:999px}
  body.surf-lumen-studio .mini-btn{border-radius:999px}
  body.surf-lumen-studio .rail-btn{border-radius:9px}
  body.surf-lumen-studio .media-card{border-radius:14px}
  body.surf-lumen-creator .pill-btn,body.surf-lumen-creator .chip,body.surf-lumen-creator .mini-btn{border-radius:10px}
  body.surf-lumen-creator .rail-btn{border-radius:10px}
  body.surf-lumen-creator .media-card{border-radius:14px}
  .lumen-hero{position:relative;overflow:hidden;border:1px solid var(--border);border-radius:20px;padding:var(--lu-hero-py,20px) 24px;background:linear-gradient(125deg,#17181e 0%,#0d0e12 58%,#131319 100%);display:flex;flex-direction:column;justify-content:center;gap:6px;flex-shrink:0;min-height:var(--lu-hero-h,164px)}
  .lumen-hero-art{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;background-repeat:no-repeat;background-position:right center;background-size:cover;opacity:.52}
  body.surf-lumen-studio .lumen-hero-art{background-image:url("/lumen/ribbons.svg")}
  body.surf-lumen-creator .lumen-hero-art{background-image:url("/lumen/contours.svg");opacity:.70}
  .lumen-hero-inner{position:relative;display:flex;flex-direction:column;gap:6px;z-index:1;width:100%}
  .lumen-hero-row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
  .lumen-hero-ctrls{display:inline-flex;align-items:center;gap:6px;flex-shrink:0}
  .lumen-size-seg{display:inline-flex;align-items:center;padding:2px;gap:2px;background:rgba(0,0,0,.45);border:1px solid var(--border);border-radius:8px}
  .lumen-size-seg button{border:none;background:transparent;color:var(--muted);padding:3px 7px;font:600 10.5px/1 var(--mono-font);cursor:pointer;border-radius:6px}
  .lumen-size-seg button:hover{color:var(--text)}
  .lumen-size-seg button.active{background:var(--high);color:var(--text)}
  .lumen-hero-eyebrow{font:500 11px/1.3 var(--mono-font);letter-spacing:.09em;text-transform:uppercase;color:var(--secondary)}
  .lumen-hero-title{font-size:var(--lu-hero-fs,40px);font-weight:600;letter-spacing:-0.045em;line-height:1.05;color:var(--text);font-variant-numeric:tabular-nums}
  .lumen-hero-sub{font-size:12.5px;color:var(--muted)}
  .lumen-hero.collapsed{padding:10px 16px;border-radius:14px;min-height:0}
  .lumen-hero.collapsed .lumen-hero-art,.lumen-hero.collapsed .lumen-hero-full{display:none}
  .lumen-hero-resizer{height:10px;cursor:ns-resize;display:flex;align-items:center;justify-content:center;flex-shrink:0;margin:2px 0 4px}
  .lumen-hero-resizer::after{content:"";width:56px;height:3px;border-radius:99px;background:var(--border);transition:background .14s,width .14s}
  .lumen-hero-resizer:hover::after,.lumen-hero-resizer.dragging::after{background:var(--primary);width:92px}
  .lumen-stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(142px,1fr));gap:10px;margin-top:4px}
  .lumen-stat-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:12px 14px;cursor:pointer;display:flex;flex-direction:column;gap:5px;transition:border-color .15s,transform .15s,background .15s;min-width:0;position:relative;z-index:2;user-select:none}
  .lumen-stat-card:hover{border-color:var(--border-strong);background:var(--elev);transform:translateY(-1px)}
  .lumen-stat-card.active{border-color:var(--text)}
  .lumen-stat-top{display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--muted);font-weight:500;min-width:0}
  .lumen-stat-top svg{flex-shrink:0}
  .lumen-stat-top span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .lumen-stat-val{font-size:21px;font-weight:600;letter-spacing:-0.03em;color:var(--text);font-variant-numeric:tabular-nums;line-height:1.1}
  .lumen-stat-val.positive{color:var(--success)}
  .lumen-stat-sub{font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .lumen-stat-bar{height:3px;border-radius:99px;background:var(--high);overflow:hidden;margin-top:2px}
  .lumen-stat-bar>div{height:100%;border-radius:99px;background:var(--text)}
  /* Revamped Lumen Folders Panel (#treePane) */
  body.is-lumen .tree-pane{background:var(--panel);border-right:1px solid var(--border);padding:12px 10px;gap:10px;min-width:180px;max-width:640px}
  body.is-lumen #treeHostHeader,body.is-lumen #hostSwitchRow{display:none!important}
  body.is-lumen:not(.lu-overview-collapsed) #drivesStripRow{display:none!important}
  body.is-lumen .cloud-box{background:transparent;border:none;border-bottom:1px solid var(--border);border-radius:0;padding:0 2px 10px;gap:7px}
  body.is-lumen .cloud-hdr{font:500 10px/1.2 var(--ui-font);letter-spacing:.09em;color:var(--muted);padding:0 2px}
  body.is-lumen .cloud-hdr .mini-btn{padding:3px 8px;font-size:10.5px;border-color:var(--border);background:var(--card);color:var(--secondary);display:inline-flex;align-items:center;gap:4px}
  body.is-lumen .cloud-hdr .mini-btn:hover{color:var(--text);border-color:var(--border-strong);background:var(--elev)}
  body.is-lumen .cloud-tab{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:5px 9px;font-size:11px;font-weight:500;color:var(--secondary)}
  body.is-lumen .cloud-tab:hover,body.is-lumen .cloud-tab.active{background:var(--high);border-color:var(--border-strong);color:var(--text)}
  body.is-lumen .tree-row{padding:7px 9px;border-radius:9px;border:1px solid transparent;gap:5px;transition:background .12s,border-color .12s}
  body.is-lumen .tree-row:hover{background:var(--elev);border-color:var(--border)}
  body.is-lumen .tree-row-top{gap:8px;font-size:12.5px;font-weight:500;color:var(--text)}
  body.is-lumen .tree-row-ico{display:inline-flex;align-items:center;justify-content:center;flex:0 0 15px;color:var(--secondary)}
  body.is-lumen.lumen-accented .tree-row-ico{color:var(--primary)}
  body.is-lumen .tree-row-size{font:450 11px/1.2 var(--mono-font);color:var(--muted);white-space:nowrap;font-variant-numeric:tabular-nums;flex-shrink:0}
  body.is-lumen .tree-row .bar{height:2px;background:var(--high);margin:0;border-radius:99px}
  body.is-lumen .tree-row .bar>div{background:var(--secondary)}
  body.is-lumen.lumen-accented .tree-row .bar>div{background:var(--primary)}
  body.is-lumen .tree-sec-hdr{display:flex;align-items:center;justify-content:space-between;gap:6px;padding:0 2px}
  body.is-lumen .tree-sec-hdr .mini-btn{padding:3px 8px;font-size:10.5px;background:var(--card);border:1px solid var(--border);color:var(--secondary);display:inline-flex;align-items:center;gap:4px}
  body.is-lumen .tree-sec-hdr .mini-btn:hover{color:var(--text);border-color:var(--border-strong);background:var(--elev)}
  body.is-lumen .chip{display:inline-flex;align-items:center;gap:6px;line-height:1.25;padding:5px 10px;flex-shrink:0}
  body.is-lumen .chip svg{flex-shrink:0;display:block}
  .resizer{width:8px!important;position:relative;z-index:20}
  .resizer:hover::after,.resizer.dragging::after{background:var(--primary)!important;width:3px!important;height:68px!important}
  .lumen-filter-bar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:16px 0 12px}
  .lumen-seg{display:inline-flex;align-items:center;padding:3px;gap:2px;background:var(--panel);border:1px solid var(--border);border-radius:999px}
  body.surf-lumen-creator .lumen-seg{border-radius:10px}
  .lumen-seg button{border:none;background:transparent;color:var(--muted);padding:5px 12px;font-size:12px;font-weight:500;cursor:pointer;border-radius:999px;white-space:nowrap;transition:background .14s,color .14s}
  body.surf-lumen-creator .lumen-seg button{border-radius:7px}
  .lumen-seg button:hover{color:var(--text)}
  .lumen-seg button.active{background:var(--high);color:var(--text);font-weight:600}
  .lumen-meta-pills{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap}
  .lumen-pill-tag{display:inline-flex;align-items:center;gap:5px;padding:5px 10px;border-radius:8px;border:1px solid var(--border);background:var(--card);font:500 11.5px/1.2 var(--mono-font);color:var(--muted);font-variant-numeric:tabular-nums}
  .lumen-pill-tag.ok{color:var(--success);border-color:rgba(119,214,175,.28);background:rgba(119,214,175,.08)}

  /* True Lumen 240px / 211px Sidebar + 62px / 56px Topbar */
  .lumen-rail-inner,.lumen-tb-left,.lumen-tb-search,.lumen-tb-right,.lumen-only{display:none}
  body:not(.is-lumen) .lumen-only{display:none!important}
  body.is-lumen .classic-only{display:none!important}
  body.is-lumen .lumen-only{display:inline-flex!important}
  body.is-lumen .titlebar{height:62px;padding:0 16px;gap:14px;background:var(--panel);border-bottom:1px solid var(--border)}
  body.surf-lumen-creator .titlebar{height:56px}
  body.is-lumen .lumen-tb-left{display:flex;align-items:center;gap:9px;flex-shrink:0;min-width:0}
  body.is-lumen .lumen-tb-wordmark{font-size:15px;font-weight:650;letter-spacing:-0.02em;color:var(--text)}
  body.is-lumen .lumen-ver-pill{font:500 11px/1 var(--mono-font);padding:4px 7px;border-radius:6px;border:1px solid var(--border);color:var(--muted);background:var(--card)}
  body.is-lumen .lumen-tb-search{display:flex;align-items:center;gap:8px;flex:1;max-width:440px;height:36px;padding:0 12px;border-radius:10px;border:1px solid var(--border);background:var(--elev);margin:0 auto;color:var(--muted)}
  body.is-lumen .lumen-tb-search:focus-within{border-color:var(--border-strong);color:var(--text)}
  body.is-lumen .lumen-tb-search input{flex:1;min-width:0;border:none;outline:none;background:transparent;color:var(--text);font-size:13px}
  body.is-lumen .lumen-tb-search input::placeholder{color:var(--muted)}
  body.is-lumen .lumen-tb-right{display:flex;align-items:center;gap:10px;flex-shrink:0}
  body.is-lumen .lumen-style-seg{display:inline-flex;align-items:center;gap:2px;padding:3px;border-radius:999px;border:1px solid var(--border);background:var(--bg)}
  body.surf-lumen-creator .lumen-style-seg{border-radius:10px}
  body.is-lumen .lumen-style-seg button{border:none;background:transparent;color:var(--muted);padding:5px 11px;font-size:12px;font-weight:500;cursor:pointer;border-radius:999px;white-space:nowrap}
  body.surf-lumen-creator .lumen-style-seg button{border-radius:7px}
  body.is-lumen .lumen-style-seg button.active{background:var(--high);color:var(--text);font-weight:600}
  body.is-lumen .lumen-upload-btn{height:36px;padding:0 16px;display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:600;border:none;background:var(--primary);color:var(--on-primary);cursor:pointer;border-radius:999px;white-space:nowrap}
  body.surf-lumen-creator .lumen-upload-btn{border-radius:10px}
  body.is-lumen .lumen-upload-btn:hover{background:#e4e5ec}
  body.is-lumen .rail{width:240px;background:var(--panel);border-right:1px solid var(--border);padding:14px 12px;align-items:stretch;gap:0;overflow-y:auto;overflow-x:hidden;transition:width 160ms cubic-bezier(.23,1,.32,1),padding 160ms cubic-bezier(.23,1,.32,1)}
  body.surf-lumen-creator .rail{width:211px}
  body.is-lumen .lumen-rail-inner{display:flex;flex-direction:column;gap:4px;flex:1;min-height:0}
  .lu-brand{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 4px 14px 8px;font-size:15px;font-weight:650;letter-spacing:-0.02em;color:var(--text)}
  .lu-brand-left{display:flex;align-items:center;gap:10px;min-width:0}
  .lu-brand svg{color:var(--text);flex-shrink:0}
  .lu-rail-toggle{width:30px;height:30px;border-radius:8px;border:1px solid transparent;background:transparent;color:var(--muted);cursor:pointer;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;transition:background .14s,color .14s,border-color .14s}
  .lu-rail-toggle:hover{background:var(--elev);color:var(--text);border-color:var(--border)}
  .lu-sec-label{font:500 10.5px/1.2 var(--ui-font);letter-spacing:.09em;text-transform:uppercase;color:var(--muted);padding:14px 10px 6px}
  .lu-nav-item{width:100%;display:flex;align-items:center;gap:10px;padding:8px 10px;border:1px solid transparent;background:transparent;color:var(--secondary);font-size:13px;font-weight:500;cursor:pointer;border-radius:9px;text-align:left;transition:background .14s,color .14s;min-width:0}
  body.surf-lumen-creator .lu-nav-item{border-radius:10px}
  .lu-nav-item:hover{background:var(--elev);color:var(--text)}
  .lu-nav-item.active{background:var(--high);color:var(--text);font-weight:600}
  .lu-nav-item > [data-lu-ico],.lu-nav-item > svg{flex:0 0 18px;width:18px;height:18px;display:inline-flex;align-items:center;justify-content:center}
  .lu-nav-item > span:not([data-lu-ico]):not(.lu-nav-dot):not(.lu-nav-badge){flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .lu-nav-dot{width:7px;height:7px;border-radius:50%;background:var(--success);flex:0 0 7px}
  .lu-nav-badge{font:500 10.5px/1 var(--mono-font);padding:3px 6px;border-radius:6px;background:var(--card);border:1px solid var(--border);color:var(--muted);flex-shrink:0}
  .lu-rail-foot{margin-top:auto;padding:12px 10px 4px;border-top:1px solid var(--border);display:flex;align-items:center;gap:8px;font:450 11.5px/1.3 var(--mono-font);color:var(--muted)}

  /* Clean Browser Area & Card Grid / Creator Table in Lumen */
  body.is-lumen .main-pane{padding:16px 28px 6px;gap:12px;background:var(--bg)}
  body.is-lumen .topbar{gap:8px;flex-wrap:nowrap;min-height:36px}
  body.is-lumen .search-row{display:none!important}
  body.is-lumen .browser-scroll{padding-bottom:84px}
  body.is-lumen .grid,body.is-lumen .grid.auto{gap:14px}
  body.is-lumen .media-card{background:var(--card);border:1px solid var(--border);border-radius:14px;overflow:hidden}
  body.is-lumen .media-card:hover{border-color:var(--border-strong)}
  body.is-lumen .thumb-wrap{background:#090a0e}
  body.is-lumen .lumen-play-ring{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none;z-index:2;opacity:.88;transition:opacity .15s,transform .15s}
  .media-card:hover .lumen-play-ring{opacity:0}
  .lumen-play-circle{width:38px;height:38px;border-radius:50%;background:rgba(0,0,0,.6);border:1px solid rgba(255,255,255,.28);display:flex;align-items:center;justify-content:center;color:#fff}
  body.is-lumen .badge{background:rgba(0,0,0,.76);border:1px solid rgba(255,255,255,.16);border-radius:6px;padding:2px 7px;font:550 10.5px/1.35 var(--mono-font);font-variant-numeric:tabular-nums}
  body.is-lumen .badge.tl{top:8px;bottom:auto;left:8px;right:auto}
  body.is-lumen .card-body{padding:12px 13px;gap:5px}
  body.is-lumen .card-title{font-size:13px;font-weight:560;color:var(--text)}
  body.is-lumen .card-meta{font:450 11.5px/1.3 var(--mono-font);color:var(--muted);font-variant-numeric:tabular-nums}
  body.is-lumen .card-actions{display:flex;gap:6px;margin-top:7px;padding-top:9px;border-top:1px solid var(--border);flex-wrap:nowrap}
  body.is-lumen .card-actions .mini-btn{flex:1;justify-content:center;display:inline-flex;align-items:center;height:28px;padding:0 8px;font-size:11.5px;font-weight:550;background:var(--elev);border:1px solid var(--border);color:var(--secondary)}
  body.is-lumen .card-actions .mini-btn:hover{border-color:var(--border-strong);color:var(--text);background:var(--high)}

  /* Lumen Creator / List Table Panel */
  body.is-lumen .list-col{gap:0;border:1px solid var(--border);border-radius:16px;background:var(--card);overflow:hidden}
  body.is-lumen .lumen-table-hdr{display:grid;grid-template-columns:minmax(220px,1fr) 90px 88px 92px 168px;gap:12px;padding:11px 16px;border-bottom:1px solid var(--border);font:500 10.5px/1.2 var(--mono-font);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);background:var(--panel)}
  body.is-lumen .list-row{border:none;border-bottom:1px solid var(--border);border-radius:0;background:transparent;padding:11px 16px;gap:12px;display:grid;grid-template-columns:minmax(220px,1fr) 90px 88px 92px 168px;align-items:center}
  body.is-lumen .list-row:last-child{border-bottom:none}
  body.is-lumen .list-row:hover{background:var(--elev)}
  body.is-lumen .list-row.selected{background:var(--high)}
  body.is-lumen .lu-cell-main{display:flex;align-items:center;gap:11px;min-width:0}
  body.is-lumen .lu-cell-mono{font:450 12px/1.2 var(--mono-font);color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
  body.is-lumen .lu-cell-acts{display:flex;align-items:center;gap:6px;justify-content:flex-end}
  body.is-lumen .lu-status-pill{display:inline-flex;align-items:center;padding:3px 8px;border-radius:6px;font:500 11px/1.2 var(--mono-font);background:var(--elev);color:var(--secondary);border:1px solid var(--border)}
  .lu-tools-pop{position:fixed;z-index:200;min-width:250px;background:var(--panel);border:1px solid var(--border-strong);border-radius:14px;padding:8px;box-shadow:0 24px 60px rgba(0,0,0,.78);display:none;flex-direction:column;gap:4px}
  body.is-lumen .lu-tools-pop.open{display:flex}
  .lu-tools-pop button{width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 10px;border:none;border-radius:8px;background:transparent;color:var(--text);font-size:12.5px;font-weight:500;cursor:pointer;text-align:left}
  .lu-tools-pop button:hover{background:var(--elev)}
  .lu-tools-pop button span.state-tag{font:500 10.5px/1 var(--mono-font);color:var(--muted)}
  .lu-tools-pop button.active span.state-tag{color:var(--success)}
  /* Fix clipped drive-strip and All/Set buttons everywhere */
  .icon-btn{width:auto;min-width:34px;padding:0 9px;font-size:11px;font-weight:600}
  .drive-strip{flex:1 1 132px;min-width:132px;padding:9px 11px}
  body.is-lumen.lu-rail-mini .rail{width:68px!important;padding:12px 8px}
  body.is-lumen.lu-rail-mini .lu-brand{justify-content:center;padding:2px 0 12px}
  body.is-lumen.lu-rail-mini .lu-brand-left,body.is-lumen.lu-rail-mini .lu-sec-label,body.is-lumen.lu-rail-mini .lu-nav-item > span:not([data-lu-ico]):not(.lu-nav-dot),body.is-lumen.lu-rail-mini .lu-nav-badge,body.is-lumen.lu-rail-mini .lu-rail-foot span{display:none!important}
  body.is-lumen.lu-rail-mini .lu-nav-item{justify-content:center;padding:10px 0;position:relative;gap:0}
  body.is-lumen.lu-rail-mini .lu-nav-dot{position:absolute;top:7px;right:8px;width:6px;height:6px;flex:0 0 6px}
  body.is-lumen.lu-rail-mini .lu-rail-foot{justify-content:center;padding:12px 0 4px}
  body.is-lumen.lu-rail-mini .lu-rail-foot .lu-nav-dot{display:block!important;position:static;width:7px;height:7px}
  body.is-lumen.lu-rail-mini #lumenRailHosts{margin-top:6px;padding-top:6px;border-top:1px solid var(--border)}
  body.is-lumen.lu-rail-mini .lu-tools-anchor{margin-top:6px;padding-top:6px;border-top:1px solid var(--border)}
  @media (max-width: 1120px){
    body.is-lumen .rail{width:68px;padding:12px 8px}
    body.is-lumen .lu-brand{justify-content:center;padding:2px 0 12px}
    body.is-lumen .lu-brand-left,body.is-lumen .lu-sec-label,body.is-lumen .lu-nav-item > span:not([data-lu-ico]):not(.lu-nav-dot),body.is-lumen .lu-rail-foot span{display:none!important}
    body.is-lumen .lu-nav-item{justify-content:center;padding:10px 0;position:relative;gap:0}
    body.is-lumen .lu-nav-dot{position:absolute;top:7px;right:8px;width:6px;height:6px;flex:0 0 6px}
    body.is-lumen .lu-rail-foot{justify-content:center;padding:12px 0 4px}
    body.is-lumen .lu-rail-foot .lu-nav-dot{display:block!important;position:static;width:7px;height:7px}
    body.is-lumen .lumen-tb-search{max-width:260px}
  }
  body.surf-neon .brand-dot{box-shadow:0 0 11px var(--primary)}
  body.surf-neon .chip.active{box-shadow:0 0 10px color-mix(in srgb,var(--primary) 35%,transparent)}
  body.surf-neon .pill-btn.primary{box-shadow:0 0 14px color-mix(in srgb,var(--primary) 38%,transparent)}
  body.surf-neon .media-card:hover{border-color:color-mix(in srgb,var(--primary) 55%,var(--border))}
  body.surf-neon .media-card.selected{box-shadow:0 0 0 1px var(--primary),0 0 14px color-mix(in srgb,var(--primary) 28%,transparent)}
  body.has-glow .brand-dot{box-shadow:0 0 calc(6px + 12px * var(--glow-strength)) var(--primary)}
  body.has-glow .chip.active{box-shadow:0 0 calc(14px * var(--glow-strength)) color-mix(in srgb,var(--primary) 42%,transparent)}
  body.has-glow .pill-btn.primary{box-shadow:0 0 calc(18px * var(--glow-strength)) color-mix(in srgb,var(--primary) 45%,transparent)}
  body.has-glow .media-card.selected{box-shadow:0 0 0 1px var(--primary),0 0 calc(18px * var(--glow-strength)) color-mix(in srgb,var(--primary) 38%,transparent)}
  body.surf-glass .titlebar,body.surf-glass .tree-pane,body.surf-glass .inspector,body.surf-glass .dialog,body.surf-glass .rail{background:color-mix(in srgb,var(--panel) 74%,transparent);backdrop-filter:blur(14px) saturate(1.25);-webkit-backdrop-filter:blur(14px) saturate(1.25)}
  body.surf-glass .media-card,body.surf-glass .section-card,body.surf-glass .drive-card{background:color-mix(in srgb,var(--card) 72%,transparent);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-color:color-mix(in srgb,var(--primary) 20%,rgba(255,255,255,.12))}
  body.surf-light ::-webkit-scrollbar-thumb{background:rgba(0,0,0,.22)}
  body.surf-light .swatch-dot{border-color:rgba(0,0,0,.18)}
  body.surf-light .badge{background:rgba(255,255,255,.88);color:#111827;border-color:rgba(0,0,0,.12)}
  body.surf-light .sel-check{background:rgba(255,255,255,.85);border-color:rgba(0,0,0,.45)}
  #ambientCanvas{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:95;display:none}
  body.ambient-on #ambientCanvas{display:block}
  body.ambient-behind #ambientCanvas{z-index:1}
  .theme-swatch-row{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px}
  .theme-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(108px,1fr));gap:7px;max-height:224px;overflow-y:auto;padding-right:3px}
  .swatch-card{flex-shrink:0;min-width:96px;padding:7px 9px;border-radius:calc(var(--ui-radius) * 0.8);border:1px solid var(--border);background:var(--elev);cursor:pointer;display:flex;flex-direction:column;gap:5px;text-align:left;transition:border-color .14s,transform .1s}
  .swatch-card:hover{border-color:var(--primary)}
  .swatch-card.active{border-color:var(--primary);background:var(--primary-container);color:var(--on-primary-container,var(--text))}
  .swatch-dots{display:flex;align-items:center;gap:4px}
  .swatch-dot{width:12px;height:12px;border-radius:50%;border:1px solid rgba(255,255,255,.22)}
  .swatch-name{font-size:11px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .color-pick-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
  .color-pill{display:flex;align-items:center;gap:8px;padding:6px 9px;border-radius:11px;border:1px solid var(--border);background:var(--elev);font-size:11px}
  .color-well{width:24px;height:24px;padding:0;border:none;border-radius:7px;background:transparent;cursor:pointer;flex-shrink:0}
  .color-well::-webkit-color-swatch-wrapper{padding:0}
  .color-well::-webkit-color-swatch{border:1px solid rgba(255,255,255,.25);border-radius:6px}

  *{box-sizing:border-box;user-select:none}
  input,textarea,pre,.selectable{user-select:text}
  html,body{height:100%;margin:0;background:var(--bg);background-image:var(--ambient-bg);color:var(--text);font-family:var(--ui-font);overflow:hidden}
  button,input,select{font:inherit;color:var(--text)}
  ::-webkit-scrollbar{width:7px;height:7px}
  ::-webkit-scrollbar-thumb{background:var(--high);border-radius:99px}
  ::-webkit-scrollbar-track{background:transparent}

  /* Frameless Edge Resize Grips */
  .win-edge{position:fixed;z-index:250}
  .win-n{top:0;left:6px;right:6px;height:5px;cursor:ns-resize}
  .win-s{bottom:0;left:6px;right:6px;height:5px;cursor:ns-resize}
  .win-w{left:0;top:6px;bottom:6px;width:5px;cursor:ew-resize}
  .win-e{right:0;top:6px;bottom:6px;width:5px;cursor:ew-resize}
  .win-nw{top:0;left:0;width:8px;height:8px;cursor:nwse-resize}
  .win-ne{top:0;right:0;width:8px;height:8px;cursor:nesw-resize}
  .win-sw{bottom:0;left:0;width:8px;height:8px;cursor:nesw-resize}
  .win-se{bottom:0;right:0;width:8px;height:8px;cursor:nwse-resize}

  /* Flush Custom Titlebar */
  .titlebar{height:38px;background:var(--panel);border-bottom:1px solid var(--border);display:flex;align-items:center;padding-left:12px;gap:10px;flex-shrink:0}
  .titlebar-drag{flex:1;height:100%;display:flex;align-items:center;gap:10px;min-width:0}
  .brand-dot{width:9px;height:9px;border-radius:50%;background:var(--primary);box-shadow:0 0 8px rgba(142,184,255,.45)}
  .brand-name{font-size:12px;font-weight:700;letter-spacing:.3px}
  .title-pill{background:var(--card);border:1px solid var(--border);border-radius:99px;padding:2px 9px;font-size:11px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:340px}
  .win-ctrls{display:none;height:100%;align-items:stretch}
  .win-ctrls.show{display:flex}
  .wbtn{width:46px;border:none;background:transparent;color:var(--muted);cursor:pointer;font-size:13px;display:flex;align-items:center;justify-content:center;transition:background .12s,color .12s}
  .wbtn:hover{background:var(--elev);color:var(--text)}
  .wbtn.close:hover{background:#8c2d38;color:#fff}

  /* Main App Frame */
  .app-wrap{display:flex;flex-direction:column;height:100vh;width:100vw;overflow:hidden}
  .shell{display:flex;flex:1;min-height:0;overflow:hidden}
  .rail{width:66px;background:var(--bg);border-right:1px solid var(--border);display:flex;flex-direction:column;align-items:center;padding:8px 5px;gap:5px;flex-shrink:0}
  .rail.hidden{display:none}
  .rail-btn{width:54px;padding:7px 4px;border-radius:13px;border:none;background:transparent;color:var(--muted);cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:3px;font-size:10px;font-weight:600;transition:background .14s,color .14s}
  .rail-btn:hover{background:var(--elev);color:var(--text)}
  .rail-btn.active{background:var(--primary-container);color:var(--primary)}
  .rail-sep{width:34px;height:1px;background:var(--border);margin:3px 0}
  .rail-spacer{flex:1}
  .saved-pill{background:var(--card);border:1px solid var(--border);border-radius:11px;padding:5px 4px;text-align:center;width:56px}
  .saved-pill b{display:block;font-size:8px;color:var(--success);letter-spacing:.4px}
  .saved-pill span{font-size:10px;font-weight:700}

  /* Adjustable Left Tree Panel */
  .tree-pane{width:300px;min-width:200px;max-width:540px;background:var(--panel);border-right:1px solid var(--border);display:flex;flex-direction:column;padding:11px;gap:9px;flex-shrink:0;overflow:hidden}
  .tree-pane.collapsed{display:none}
  .resizer{width:6px;cursor:col-resize;background:transparent;flex-shrink:0;display:flex;align-items:center;justify-content:center}
  .resizer::after{content:"";width:2px;height:44px;border-radius:99px;background:var(--border);transition:background .15s}
  .resizer:hover::after{background:var(--primary)}
  .resizer.hidden{display:none}

  .host-box{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:8px 10px;display:flex;align-items:center;gap:8px;cursor:pointer;flex:1;min-width:0}
  .host-box:hover{border-color:var(--primary)}
  .host-title{font-size:13px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .host-sub{font-size:11px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .icon-btn{width:33px;height:33px;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text);cursor:pointer;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0}
  .icon-btn:hover{border-color:var(--primary);color:var(--primary)}

  .chip-row{display:flex;gap:6px;overflow-x:auto;padding-bottom:2px;flex-shrink:0}
  .chip{padding:5px 10px;border-radius:99px;border:1px solid var(--border);background:var(--card);color:var(--muted);font-size:11px;font-weight:600;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}
  .chip:hover{color:var(--text);border-color:var(--high)}
  .chip.active{background:var(--primary-container);border-color:var(--primary);color:var(--on-primary-container,var(--primary))}
  .dot{width:6px;height:6px;border-radius:50%;background:var(--muted)}
  .chip.active .dot{background:var(--success)}

  .drive-strip{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:7px 9px;cursor:pointer;min-width:128px}
  .drive-strip.active,.drive-strip.drop-target{border-color:var(--primary)}
  .cloud-box{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:7px 8px;display:flex;flex-direction:column;gap:5px;flex-shrink:0}
  .cloud-hdr{display:flex;align-items:center;justify-content:space-between;font-size:10px;font-weight:700;color:var(--muted);letter-spacing:.4px}
  .cloud-tab{background:var(--elev);border:1px solid var(--border);border-radius:10px;padding:5px 9px;font-size:11px;font-weight:600;color:var(--text);cursor:pointer;display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
  .cloud-tab:hover,.cloud-tab.active,.cloud-tab.drop-target{border-color:var(--primary);color:var(--primary);background:var(--primary-container)}
  .bar{height:5px;border-radius:99px;background:var(--elev);overflow:hidden;margin:4px 0 3px}
  .bar>div{height:100%;background:var(--primary);border-radius:99px}

  .tree-scroll{flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:3px;padding-right:2px}
  .tree-row{padding:7px 9px;border-radius:11px;border:1px solid transparent;background:transparent;cursor:pointer;display:flex;flex-direction:column;gap:4px;text-align:left}
  .tree-row:hover{background:var(--card);border-color:var(--border)}
  .tree-row-top{display:flex;align-items:center;gap:7px;font-size:12px;font-weight:600}
  .tree-row-name{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .tree-file-row{flex-direction:row;align-items:center;gap:8px;padding:5px 8px}
  .tree-file-thumb{width:38px;height:24px;border-radius:6px;object-fit:cover;background:#0a0b10;border:1px solid var(--border);flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:9px;font-weight:700;color:var(--primary)}

  /* Center Browser Pane */
  .main-pane{flex:1;display:flex;flex-direction:column;min-width:0;padding:11px 14px 6px;gap:9px;overflow:hidden;position:relative;container-type:inline-size}
  .topbar{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
  .crumbs{display:flex;align-items:center;gap:4px;overflow-x:auto;flex:1;min-width:160px;padding:2px 0}
  .crumb{padding:4px 8px;border-radius:8px;background:var(--card);border:1px solid var(--border);font-size:11px;font-weight:600;color:var(--muted);cursor:pointer;white-space:nowrap}
  .crumb:hover{color:var(--text);border-color:var(--primary)}
  .crumb.last{color:var(--text);background:var(--elev)}

  .pill-btn{padding:6px 11px;border-radius:11px;border:1px solid var(--border);background:var(--card);color:var(--text);font-size:12px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
  .pill-btn:hover:not(:disabled){border-color:var(--primary)}
  .pill-btn:disabled{opacity:.38;cursor:default}
  .pill-btn.primary{background:var(--primary);color:var(--on-primary);border-color:transparent}
  .pill-btn.danger{color:var(--danger);border-color:#44282c;background:#1e1214}

  .search-row{display:flex;gap:7px;align-items:center;flex-wrap:wrap}
  .input{background:var(--card);border:1px solid var(--border);border-radius:11px;padding:7px 11px;outline:none;font-size:12px}
  .input:focus{border-color:var(--primary)}

  .browser-scroll{flex:1;overflow-y:auto;padding-bottom:84px;position:relative}
  .browser-scroll.drop-target{outline:2px dashed var(--primary);outline-offset:-4px;background:rgba(142,184,255,.04)}
  .marquee-rect{position:fixed;border:1.5px solid var(--primary);background:rgba(142,184,255,.16);border-radius:4px;pointer-events:none;z-index:45;display:none}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(max(175px,calc((100% - (var(--grid-cols,4) - 1) * 10px) / var(--grid-cols,4))),1fr));gap:10px}
  .grid.auto{grid-template-columns:repeat(auto-fill,minmax(var(--card-min,195px),1fr))}
  .media-card{background:var(--card);border:1px solid var(--border);border-radius:var(--ui-radius);overflow:hidden;cursor:pointer;display:flex;flex-direction:column;position:relative;transition:border-color .14s,transform .1s}
  .media-card:hover{border-color:var(--high)}
  .media-card.focused{border-color:var(--secondary)}
  .media-card.selected{border-color:var(--primary);box-shadow:0 0 0 1px var(--primary);background:var(--elev)}
  .sel-check{position:absolute;top:7px;left:7px;width:21px;height:21px;border-radius:99px;border:2px solid rgba(255,255,255,.72);background:rgba(0,0,0,.62);color:#000;font-size:11px;font-weight:900;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .12s;z-index:4;cursor:pointer}
  .media-card:hover .sel-check,.list-row:hover .sel-check,body.has-selection .sel-check,.split-pane.has-selection .sel-check,body.select-mode .sel-check,.selected .sel-check{opacity:1}
  .selected .sel-check{background:var(--primary);border-color:var(--primary);color:var(--on-primary)}
  .thumb-wrap{position:relative;width:100%;aspect-ratio:var(--card-aspect,16/10);background:#07080b;overflow:hidden;display:flex;align-items:center;justify-content:center}
  .thumb-wrap img{width:100%;height:100%;object-fit:cover;display:block}
  .sb-hover{position:absolute;inset:0;background-repeat:no-repeat;background-color:#000;display:none;pointer-events:none;z-index:2}
  .sb-bar{position:absolute;left:0;right:0;bottom:0;height:4px;background:rgba(0,0,0,.55);display:none;pointer-events:none;z-index:4}
  .sb-bar-fill{height:100%;width:0%;background:var(--primary);box-shadow:0 0 8px var(--primary)}
  .sb-time{position:absolute;top:7px;right:7px;background:rgba(0,0,0,.84);color:#fff;border:1px solid rgba(255,255,255,.18);padding:2px 7px;border-radius:7px;font-size:10px;font-weight:700;font-family:Consolas,monospace;display:none;pointer-events:none;z-index:4}
  .sb-loading{position:absolute;inset:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.10),transparent);background-size:200% 100%;animation:dvShimmer 1.1s infinite;display:none;pointer-events:none;z-index:3}
  @keyframes dvShimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}
  .badge{position:absolute;bottom:6px;right:6px;background:rgba(0,0,0,.8);border:1px solid rgba(255,255,255,.12);padding:2px 6px;border-radius:6px;font-size:10px;font-weight:700}
  .badge.tl{right:auto;left:6px;top:auto;bottom:6px}
  .card-body{padding:8px 10px;display:flex;flex-direction:column;gap:4px}
  .card-title{font-size:12px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .card-meta{display:flex;align-items:center;justify-content:space-between;font-size:11px;color:var(--muted)}
  .card-actions{display:flex;gap:4px;margin-top:2px;flex-wrap:wrap}
  .mini-btn{padding:3px 7px;border-radius:7px;border:1px solid var(--border);background:var(--elev);color:var(--text);font-size:10px;font-weight:600;cursor:pointer;white-space:nowrap}
  .mini-btn:hover{border-color:var(--primary);color:var(--primary)}

  .list-col{display:flex;flex-direction:column;gap:5px}
  .list-col.compact{gap:3px}
  .list-row{background:var(--card);border:1px solid var(--border);border-radius:13px;padding:7px 11px;display:flex;align-items:center;gap:11px;cursor:pointer;position:relative}
  .list-row .sel-check{position:static;flex-shrink:0;width:18px;height:18px;opacity:.45}
  .list-col.compact .list-row{padding:5px 9px;border-radius:10px}
  .list-row:hover{border-color:var(--high)}
  .list-row.selected{border-color:var(--primary);background:var(--elev)}
  .list-thumb{width:64px;height:40px;border-radius:8px;background:#07080b;object-fit:cover;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:10px;color:var(--muted);font-weight:700}
  .list-col.compact .list-thumb{width:46px;height:30px}

  /* Split Dual-Pane Browser */
  .split-pane{flex:0 0 460px;min-width:290px;max-width:65vw;border-left:1px solid var(--border);background:var(--bg)}
  .split-hdr{display:flex;align-items:center;gap:6px;padding:6px 8px;background:var(--panel);border:1px solid var(--border);border-radius:12px;flex-wrap:wrap}
  .est-box{background:var(--elev);border:1px solid var(--border);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:8px}
  .est-bar{height:8px;border-radius:99px;background:var(--high);overflow:hidden;position:relative}
  .est-bar-fill{height:100%;background:var(--success);border-radius:99px;transition:width .2s}

  /* Adjustable Right Inspector Panel & Bottom Job Queue Drawer */
  .insp-pane{width:295px;min-width:220px;max-width:460px;background:var(--panel);border-left:1px solid var(--border);display:flex;flex-direction:column;padding:0;overflow:hidden;flex-shrink:0}
  .insp-pane.hidden{display:none}
  .insp-hdr{padding:11px 12px 9px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:6px;flex-shrink:0}
  .insp-scroll{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:9px;min-height:110px}
  .queue-dock{border-top:1px solid var(--border);background:#07080b;display:flex;flex-direction:column;max-height:46%;min-height:40px;flex-shrink:0}
  .queue-dock-hdr{padding:8px 11px;display:flex;align-items:center;gap:6px;background:var(--card);border-bottom:1px solid var(--border);cursor:pointer;flex-shrink:0}
  .queue-list{overflow-y:auto;padding:8px;display:flex;flex-direction:column;gap:7px;flex:1}
  .queue-dock.collapsed .queue-list{display:none}
  .job-card{background:var(--card);border:1px solid var(--border);border-radius:11px;padding:8px 9px;display:flex;flex-direction:column;gap:5px;font-size:11px}
  .job-card.running{border-color:var(--primary)}
  .job-card.done{border-color:#264636}
  .job-card.error{border-color:#57282e}
  .job-prog-track{height:6px;border-radius:99px;background:var(--high);overflow:hidden}
  .job-prog-fill{height:100%;background:var(--primary);border-radius:99px;transition:width .25s ease}
  .job-card.done .job-prog-fill{background:var(--success)}
  .job-card.error .job-prog-fill{background:var(--danger)}
  .job-badge{font-size:9px;font-weight:700;padding:2px 6px;border-radius:99px;background:var(--elev);color:var(--muted);text-transform:uppercase}
  .job-card.running .job-badge{background:var(--primary-container);color:var(--primary)}
  .job-card.done .job-badge{background:#183424;color:var(--success)}
  .job-card.error .job-badge{background:#3a191d;color:var(--danger)}

  /* Window-Wide Activity & Loading Progress Strip */
  .win-progress{height:3px;width:100%;background:transparent;position:relative;overflow:hidden;flex-shrink:0;z-index:120}
  .win-progress.active{background:rgba(142,184,255,.14)}
  .win-progress-fill{height:100%;width:0%;background:var(--primary);transition:width .2s ease;opacity:0}
  .win-progress.active .win-progress-fill{opacity:1}
  .win-progress.indeterminate .win-progress-fill{width:34%;position:absolute;animation:dvSlide 1.15s infinite ease-in-out}
  @keyframes dvSlide{0%{left:-36%}100%{left:102%}}

  .kv-row{display:flex;justify-content:space-between;gap:8px;font-size:11px;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.04)}
  .kv-row span{color:var(--muted)}
  .kv-row b{text-align:right;word-break:break-all;font-weight:600}

  /* Bottom Status Footer */
  .footer-bar{height:28px;background:var(--panel);border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;padding:0 14px;font-size:11px;color:var(--muted);flex-shrink:0;gap:10px}

  .sel-bar{position:absolute;bottom:14px;left:14px;right:14px;background:var(--high);border:1px solid var(--primary);border-radius:16px;padding:9px 14px;display:none;align-items:center;gap:8px;z-index:20;box-shadow:0 12px 30px rgba(0,0,0,.65)}
  .sel-bar.open{display:flex}

  /* Customize Grid Popover */
  .popover{position:absolute;top:52px;right:18px;width:300px;background:var(--panel);border:1px solid var(--border);border-radius:18px;padding:14px;display:none;flex-direction:column;gap:10px;z-index:50;box-shadow:0 16px 40px rgba(0,0,0,.85)}
  .popover.open{display:flex}

  /* Overlays & Modals */
  .overlay{position:fixed;inset:38px 0 0 0;background:#000;display:none;flex-direction:column;z-index:60}
  .overlay.fullscreen-all{inset:0}
  .overlay.open{display:flex}
  .overlay.fullscreen-all:not(.studio-open) .hud-bottom{position:absolute;left:0;right:0;bottom:0;z-index:9;background:linear-gradient(0deg,rgba(0,0,0,.92) 0%,rgba(0,0,0,.72) 78%,transparent 100%);border-top:0}
  .overlay.fullscreen-all .hud-top,.overlay.fullscreen-all .hud-bottom{transition:opacity .22s ease,transform .22s ease}
  .overlay.fullscreen-all.hud-idle:not(.studio-open) .hud-top{opacity:0;transform:translateY(-100%);pointer-events:none}
  .overlay.fullscreen-all.hud-idle:not(.studio-open) .hud-bottom{opacity:0;transform:translateY(100%);pointer-events:none}
  .overlay.fullscreen-all.hud-idle:not(.studio-open) #vidBufferBar{opacity:0;pointer-events:none}
  .overlay.fullscreen-all.hud-idle:not(.studio-open) #cinemaWrap{cursor:none}
  .dialog-bg{position:fixed;inset:0;background:rgba(0,0,0,.78);display:none;align-items:center;justify-content:center;z-index:90;padding:18px}
  .dialog-bg.open{display:flex}
  .dialog{width:min(780px,96vw);max-height:88vh;background:var(--panel);border:1px solid var(--border);border-radius:22px;display:flex;flex-direction:column;overflow:hidden}
  .dialog-hdr{padding:14px 18px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:10px}
  .dialog-body{padding:16px 18px;overflow-y:auto;display:flex;flex-direction:column;gap:13px}
  .section-card{background:var(--card);border:1px solid var(--border);border-radius:var(--ui-radius);padding:13px;display:flex;flex-direction:column;gap:9px}
  .drives-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(255px,1fr));gap:10px}
  .drive-card{background:var(--panel);border:1px solid var(--border);border-radius:13px;padding:12px;cursor:pointer;display:flex;flex-direction:column;gap:5px}
  .drive-card:hover{border-color:var(--primary)}

  /* VLC-Rival Video Player & Crop/Cut Studio */
  .cinema-wrap{flex:1;position:relative;display:flex;align-items:center;justify-content:center;background:#000;overflow:hidden;min-height:0}
  .video-box{position:relative;overflow:hidden;flex-shrink:0;background:#000}
  .video-stage{position:absolute;left:0;top:0}
  .video-stage video{position:absolute;left:50%;top:50%;display:block;max-width:none;max-height:none;object-fit:fill}
  .video-stage .vid-scrub-preview{position:absolute;left:50%;top:50%;display:none;max-width:none;max-height:none;object-fit:fill;pointer-events:none;z-index:2;background:#000}
  .video-stage .vid-scrub-preview.show{display:block}
  .vid-scrub-hud{position:absolute;bottom:22px;left:50%;transform:translateX(-50%);background:rgba(8,10,16,.90);border:1px solid var(--primary);color:var(--text);padding:5px 14px;border-radius:999px;font-size:13px;font-weight:700;font-family:Consolas,monospace;pointer-events:none;z-index:15;display:none;align-items:center;gap:8px;box-shadow:0 8px 24px rgba(0,0,0,.85);backdrop-filter:blur(8px)}
  .vid-scrub-hud.show{display:flex}
  .overlay.fullscreen-all .vid-scrub-hud{bottom:96px}

  /* Interactive Visual Crop Box Overlay */
  .crop-layer{position:absolute;inset:0;display:none;cursor:crosshair;z-index:3}
  .crop-layer.active{display:block}
  .crop-shade{position:absolute;background:rgba(0,0,0,.64);pointer-events:none}
  .crop-rect{position:absolute;border:2px solid var(--primary);box-shadow:0 0 0 1px rgba(0,0,0,.6);cursor:move}
  .crop-grid-v1,.crop-grid-v2{position:absolute;top:0;bottom:0;width:1px;background:rgba(255,255,255,.28);pointer-events:none}
  .crop-grid-v1{left:33.33%}.crop-grid-v2{left:66.66%}
  .crop-grid-h1,.crop-grid-h2{position:absolute;left:0;right:0;height:1px;background:rgba(255,255,255,.28);pointer-events:none}
  .crop-grid-h1{top:33.33%}.crop-grid-h2{top:66.66%}
  .ch{position:absolute;width:12px;height:12px;background:var(--primary);border:2px solid #000;border-radius:3px}
  .ch-nw{top:-6px;left:-6px;cursor:nwse-resize}.ch-ne{top:-6px;right:-6px;cursor:nesw-resize}
  .ch-sw{bottom:-6px;left:-6px;cursor:nesw-resize}.ch-se{bottom:-6px;right:-6px;cursor:nwse-resize}
  .ch-n{top:-6px;left:50%;transform:translateX(-50%);cursor:ns-resize}.ch-s{bottom:-6px;left:50%;transform:translateX(-50%);cursor:ns-resize}
  .ch-w{left:-6px;top:50%;transform:translateY(-50%);cursor:ew-resize}.ch-e{right:-6px;top:50%;transform:translateY(-50%);cursor:ew-resize}
  .crop-readout{position:absolute;top:8px;left:50%;transform:translateX(-50%);background:rgba(0,0,0,.84);border:1px solid var(--primary);color:var(--primary);padding:3px 10px;border-radius:99px;font-size:11px;font-weight:700;pointer-events:none;white-space:nowrap}
  .crop-preview-badge{position:absolute;bottom:14px;left:50%;transform:translateX(-50%);background:rgba(12,18,28,.88);border:1px solid var(--primary);color:var(--primary);padding:5px 12px;border-radius:99px;font-size:11px;font-weight:700;cursor:pointer;z-index:6;display:none;box-shadow:0 6px 18px rgba(0,0,0,.7)}
  .crop-preview-badge.open{display:flex;align-items:center;gap:8px}

  /* Cinema Transport HUD */
  .hud-top{position:absolute;top:0;left:0;right:0;background:linear-gradient(180deg,rgba(0,0,0,.85),transparent);padding:12px 18px;display:flex;align-items:center;gap:10px;transition:opacity .25s;z-index:8}
  .hud-bottom{background:var(--panel);border-top:1px solid var(--border);padding:10px 16px;display:flex;flex-direction:column;gap:8px;flex-shrink:0}
  .timeline-wrap{position:relative;height:22px;display:flex;align-items:center;cursor:pointer}
  .timeline-track{width:100%;height:6px;background:var(--high);border-radius:99px;position:relative;overflow:visible;transition:height .12s ease}
  .timeline-wrap:hover .timeline-track,.timeline-wrap.scrubbing .timeline-track{height:9px}
  .timeline-buf{position:absolute;top:0;bottom:0;left:0;background:rgba(255,255,255,.10);border-radius:99px}
  .timeline-fill{position:absolute;top:0;bottom:0;left:0;background:var(--primary);border-radius:99px}
  .timeline-fill::after{content:"";position:absolute;right:-5px;top:50%;transform:translateY(-50%);width:10px;height:10px;border-radius:50%;background:var(--primary);box-shadow:0 0 0 2px rgba(0,0,0,.55)}
  .timeline-ab{position:absolute;top:0;bottom:0;background:rgba(165,199,180,.35);display:none}
  .timeline-thumb-tip{position:absolute;bottom:24px;transform:translateX(-50%);background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:4px;display:none;flex-direction:column;align-items:center;gap:3px;pointer-events:none;z-index:20;box-shadow:0 8px 24px rgba(0,0,0,.8)}
  .sb-tip-img{width:140px;height:78px;border-radius:7px;background-repeat:no-repeat;background-color:#000}

  .studio-drawer{background:var(--panel);border-top:1px solid var(--border);padding:10px 14px 10px;display:none;flex-direction:column;gap:7px;max-height:52vh;min-height:110px;height:215px;overflow-y:auto;flex-shrink:0}
  .studio-drawer.open{display:flex}
  /* CapCut Desktop Studio 3-Zone Resizable Layout */
  .capcut-upper{flex:1;min-height:160px;display:flex;flex-direction:row;overflow:hidden;position:relative;background:#000}
  .overlay.studio-open .hud-top{position:relative;background:var(--panel);border-bottom:1px solid var(--border);padding:8px 14px;flex-shrink:0}
  .overlay.studio-open #vidBufferBar{top:auto;position:relative;z-index:12;flex-shrink:0}
  .studio-only{display:none !important}
  .overlay.studio-open .studio-only{display:inline-flex !important}
  .overlay.studio-open .non-studio-only{display:none !important}
  .studio-v-splitter{width:6px;cursor:col-resize;background:transparent;border-left:1px solid var(--border);flex-shrink:0;display:none;transition:background .15s;z-index:15}
  .studio-v-splitter:hover,.studio-v-splitter.dragging{background:var(--primary)}
  .overlay.studio-open .studio-v-splitter{display:block}
  .overlay.studio-open.insp-collapsed .studio-v-splitter,.overlay.studio-open.insp-collapsed .studio-inspector{display:none !important}
  .studio-h-splitter{height:6px;cursor:row-resize;background:var(--panel);border-top:1px solid var(--border);flex-shrink:0;display:none;transition:background .15s;position:relative;z-index:15}
  .studio-h-splitter::after{content:"";position:absolute;left:50%;top:2px;transform:translateX(-50%);width:44px;height:2px;border-radius:99px;background:rgba(255,255,255,.28)}
  .studio-h-splitter:hover,.studio-h-splitter.dragging{background:var(--primary)}
  .overlay.studio-open .studio-h-splitter{display:block}
  .studio-inspector{width:340px;min-width:250px;max-width:560px;background:var(--panel);display:none;flex-direction:column;overflow:hidden;flex-shrink:0;border-left:1px solid var(--border)}
  .overlay.studio-open .studio-inspector{display:flex}
  .cc-tabs{display:flex;gap:2px;padding:7px 8px;border-bottom:1px solid var(--border);background:var(--card);flex-shrink:0}
  .cc-tab{flex:1;padding:6px 4px;border-radius:8px;border:0;background:transparent;color:var(--muted);font-size:11px;font-weight:700;cursor:pointer;white-space:nowrap}
  .cc-tab:hover{color:var(--text);background:rgba(255,255,255,.06)}
  .cc-tab.active{background:var(--primary);color:#0b0d10}
  .cc-panel{display:none;flex:1;overflow-y:auto;padding:12px;flex-direction:column;gap:11px}
  .cc-panel.active{display:flex}
  .cc-preset-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
  .cc-preset{padding:7px 6px;border-radius:9px;border:1px solid var(--border);background:var(--card);color:var(--text);font-size:11px;font-weight:700;cursor:pointer;text-align:center}
  .cc-preset:hover{border-color:var(--primary);color:var(--primary)}
  .cc-slider-card{display:flex;flex-direction:column;gap:5px;background:var(--card);border:1px solid var(--border);border-radius:10px;padding:9px 11px}
  .cc-slider-hdr{display:flex;justify-content:space-between;align-items:center;font-size:11.5px;color:var(--muted)}
  .cc-slider-hdr b{color:var(--text);font-family:Consolas,monospace;font-size:11.5px}
  .cc-slider{width:100%;height:22px;margin:0;accent-color:var(--primary)}
  .cc-group-label{font-size:10px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-top:2px}
  .cc-size-pills{display:inline-flex;align-items:center;gap:2px;background:var(--card);border:1px solid var(--border);border-radius:9px;padding:2px}
  .cc-size-btn{border:0;background:transparent;color:var(--muted);font-size:10.5px;font-weight:700;padding:3px 7px;border-radius:6px;cursor:pointer}
  .cc-size-btn:hover,.cc-size-btn.active{background:var(--primary);color:#0b0d10}
  .cc-tl-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;padding-bottom:2px}
  .dv-cut-pills{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
  .dv-cut-pill{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;font-size:11px;background:var(--card);color:var(--muted);border:1px solid var(--border);cursor:pointer}
  .dv-cut-pill.active{background:var(--primary);color:#0b0d10;border-color:var(--primary);font-weight:700}
  .dv-cut-del{opacity:0.75;font-weight:700;padding:0 2px}
  .dv-cut-del:hover{opacity:1}
  .sb-strip{position:relative;height:56px;margin:10px 8px 2px;cursor:pointer;user-select:none}
  .sb-frames{position:relative;width:100%;height:100%;border-radius:10px;overflow:hidden;background:var(--card);border:1px solid var(--border)}
  .sb-row{display:flex;height:100%;width:100%}
  .sb-cell{flex:1;background-size:400% 400%;background-repeat:no-repeat}
  .trim-mask-l,.trim-mask-r{position:absolute;top:0;bottom:0;background:rgba(0,0,0,.74);pointer-events:none}
  .trim-mask-l{left:0}.trim-mask-r{right:0}
  .trim-window{position:absolute;top:-1px;bottom:-1px;border-top:3px solid var(--primary);border-bottom:3px solid var(--primary);pointer-events:none;box-shadow:inset 0 0 0 1px rgba(165,199,180,.28)}
  .trim-playhead{position:absolute;top:-3px;bottom:-3px;width:2px;background:#fff;box-shadow:0 0 6px #000;pointer-events:none;z-index:4}
  .trim-handle{position:absolute;top:-4px;bottom:-4px;width:14px;background:var(--primary);border:2px solid #0a0f18;border-radius:5px;cursor:ew-resize;z-index:6;display:flex;align-items:center;justify-content:center;transform:translateX(-50%);box-shadow:0 2px 10px rgba(0,0,0,.7)}
  .trim-handle::after{content:"";width:2px;height:20px;border-left:1px solid #0a0f18;border-right:1px solid #0a0f18;opacity:.75}
  .trim-handle:hover,.trim-handle.active{background:#c5e5d2;transform:translateX(-50%) scaleX(1.12)}
  .trim-handle-tag{position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%);background:#0a0f18;border:1px solid var(--primary);color:var(--primary);font-size:10px;font-weight:700;font-family:Consolas,monospace;padding:1px 6px;border-radius:6px;white-space:nowrap;pointer-events:none}

  input[type=range]{accent-color:var(--primary);cursor:pointer}
  .studio-color-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding-top:6px;border-top:1px solid var(--border)}
  .studio-slider-group{display:inline-flex;align-items:center;gap:6px;background:var(--card);border:1px solid var(--border);border-radius:10px;padding:4px 9px;font-size:11px;color:var(--muted)}
  .studio-slider{width:140px;height:20px;margin:0}
  .studio-val{min-width:38px;text-align:right;font-family:Consolas,monospace;font-size:11px;font-weight:700;color:var(--text)}
  .ctx-menu{position:fixed;background:var(--elev);border:1px solid var(--border);border-radius:13px;padding:5px;min-width:190px;max-height:calc(100vh - 16px);overflow-y:auto;display:none;flex-direction:column;gap:2px;z-index:250;box-shadow:0 16px 36px rgba(0,0,0,.85)}
  .ctx-menu.open{display:flex}
  .ctx-item{padding:7px 11px;border:none;background:transparent;text-align:left;border-radius:8px;font-size:12px;cursor:pointer;display:flex;justify-content:space-between}
  .ctx-item:hover{background:var(--primary-container);color:var(--primary)}
  .ctx-item.danger{color:var(--danger)}

  .drop-mask{position:fixed;inset:0;background:rgba(14,22,38,.86);border:3px dashed var(--primary);display:none;align-items:center;justify-content:center;z-index:210;font-size:20px;font-weight:700;color:var(--primary)}
  .drop-mask.open{display:flex}
  .toast{position:fixed;bottom:36px;right:18px;background:var(--high);border:1px solid var(--primary);color:var(--text);padding:9px 16px;border-radius:12px;font-size:12px;font-weight:600;z-index:220;display:none;box-shadow:0 10px 26px rgba(0,0,0,.78);max-width:min(420px,calc(100vw - 36px))}
  .toast.open{display:block}

  @media (max-width: 1240px){
    .main-pane{padding:8px 10px 6px;gap:6px}
    .topbar{gap:5px}
    .search-row{gap:5px}
    .pill-btn{padding:5px 9px;font-size:11px}
    .tree-pane{max-width:min(270px,34vw)}
    .insp-pane.drawer-open{position:fixed;top:38px;bottom:28px;right:0;z-index:48;box-shadow:-12px 0 32px rgba(0,0,0,.75);display:flex !important}
  }
  @media (max-width: 920px){
    .tree-pane.drawer-open{position:fixed;top:38px;bottom:28px;left:66px;z-index:48;width:min(320px,calc(100vw - 76px)) !important;max-width:none;box-shadow:12px 0 32px rgba(0,0,0,.75);display:flex !important}
  }
  @media (max-width: 680px){
    .rail{display:none !important}
    .tree-pane.drawer-open{left:0;width:min(320px,calc(100vw - 16px)) !important}
  }
</style>
</head>
<body>
<canvas id="ambientCanvas" aria-hidden="true"></canvas>

<!-- Frameless Edge/Corner Resize Grips (Active inside Desktop App) -->
<div id="winEdges" style="display:none">
  <div class="win-edge win-n" data-edge="n"></div><div class="win-edge win-s" data-edge="s"></div>
  <div class="win-edge win-w" data-edge="w"></div><div class="win-edge win-e" data-edge="e"></div>
  <div class="win-edge win-nw" data-edge="nw"></div><div class="win-edge win-ne" data-edge="ne"></div>
  <div class="win-edge win-sw" data-edge="sw"></div><div class="win-edge win-se" data-edge="se"></div>
</div>

<div class="app-wrap">
  <!-- Flush Title Bar (Classic) / Clean 62px Lumen Top Bar -->
  <header class="titlebar" id="titleBar">
    <div class="titlebar-drag pywebview-drag-region classic-only" id="dragRegion">
      <span class="brand-dot"></span>
      <span class="brand-name">DeckVault</span>
      <span class="title-pill" id="titleStatusPill">Connecting...</span>
    </div>
    <button class="mini-btn classic-only" id="titleStyleBtn" onclick="cycleQuickStyle()" title="Quick switch between Lumen Studio, Lumen Creator, and Classic styles">Lumen Studio</button>
    <button class="mini-btn classic-only" id="titleUpdateBtn" onclick="openUpdatesModal()" title="Check GitHub Updates &amp; Changelog">Updates</button>
    <button class="mini-btn classic-only" onclick="openAllDrives()" title="All Drives & Devices">All Drives</button>
    <button class="mini-btn classic-only" onclick="openDevicesModal()" title="Pair Devices">Pair</button>
    <button class="mini-btn classic-only" onclick="openSettingsModal()" title="Settings">Settings</button>

    <div class="lumen-tb-left pywebview-drag-region">
      <span class="lumen-tb-wordmark">DeckVault</span>
      <span class="lumen-ver-pill">v1.8.4</span>
    </div>
    <label class="lumen-tb-search" for="lumenTopSearch">
      <span data-lu-ico="search" data-lu-size="15"></span>
      <input id="lumenTopSearch" type="search" placeholder="Search files, folders, or drives... (Ctrl+F)" oninput="syncFromLumenSearch(this.value)" onkeydown="if(event.key==='Enter'){state.globalSearch=true;document.getElementById('globalSearchChip')?.classList.add('active');runGlobalSearch()}"/>
    </label>
    <div class="lumen-tb-right">
      <div class="lumen-style-seg" role="group" aria-label="Theme Style">
        <button id="luSegStudio" onclick="setLumenStyle('lumen_studio')">Studio</button>
        <button id="luSegCreator" onclick="setLumenStyle('lumen_creator')">Creator</button>
        <button id="luSegClassic" onclick="setLumenStyle('hybrid')">Classic</button>
      </div>
      <button class="lumen-upload-btn" onclick="document.getElementById('uploadInput').click()">
        <span data-lu-ico="upload" data-lu-size="15"></span>
        <span>Upload</span>
      </button>
    </div>

    <div class="win-ctrls" id="winCtrls">
      <button class="wbtn" onclick="winAction('minimize')" title="Minimize">&#8212;</button>
      <button class="wbtn" onclick="winAction('toggle_max')" title="Maximize / Restore">&#9723;</button>
      <button class="wbtn close" onclick="winAction('close')" title="Close">&#10005;</button>
    </div>
  </header>
  <div class="win-progress" id="globalLoadBar"><div class="win-progress-fill" id="globalLoadFill"></div></div>

  <div class="shell">
    <!-- Slim Navigation Rail (Classic 66px) / True Lumen Sidebar (240px Studio, 211px Creator) -->
    <nav class="rail" id="sideRail">
      <button class="rail-btn classic-only" onclick="togglePane()" title="Toggle Folder Panel">Folders</button>
      <button class="rail-btn active classic-only" id="railBrowse" onclick="showBrowseMode()">Browse</button>
      <button class="rail-btn classic-only" id="railGallery" onclick="loadAllFilesGallery(true)" title="All Files Gallery (Newest First)">Gallery</button>
      <button class="rail-btn classic-only" id="railDrives" onclick="openAllDrives()">Drives</button>
      <button class="rail-btn classic-only" id="railCloud" onclick="openCloudModal()" title="Google Drive & Connected Cloud Storage">Cloud</button>
      <button class="rail-btn classic-only" id="railHogs" onclick="loadSpaceHogs()">Hogs</button>
      <button class="rail-btn classic-only" id="railScanner" onclick="openStorageScanner()" title="Full-PC Folder Size Tree Scanner">Scanner</button>
      <div class="rail-sep classic-only"></div>
      <div id="railHosts" class="classic-only" style="display:flex;flex-direction:column;gap:5px;width:100%;align-items:center"></div>
      <div class="rail-spacer classic-only"></div>
      <div class="saved-pill classic-only" id="savedPill" style="display:none"><b>SAVED</b><span id="savedText">0 B</span></div>
      <button class="rail-btn classic-only" onclick="toggleSplitView()" title="Toggle Split View">Split</button>
      <button class="rail-btn classic-only" onclick="toggleInspector()" title="Toggle Details Inspector">Info</button>
      <button class="rail-btn classic-only" onclick="openDevicesModal()">Devices</button>
      <button class="rail-btn classic-only" onclick="openSettingsModal()">Settings</button>

      <div class="lumen-rail-inner">
        <div class="lu-brand">
          <div class="lu-brand-left">
            <span data-lu-ico="vault" data-lu-size="20"></span>
            <span>DeckVault</span>
          </div>
          <button class="lu-rail-toggle" id="luRailToggleBtn" onclick="toggleLumenRail()" title="Collapse sidebar to icons">
            <span data-lu-ico="sidebar" data-lu-size="16"></span>
          </button>
        </div>
        <div class="lu-sec-label">Workspace</div>
        <button class="lu-nav-item active" id="luNavBrowse" onclick="showBrowseMode()" title="Browse"><span data-lu-ico="folder" data-lu-size="18"></span><span>Browse</span></button>
        <button class="lu-nav-item" id="luNavGallery" onclick="loadAllFilesGallery(true)" title="Gallery"><span data-lu-ico="albums" data-lu-size="18"></span><span>Gallery</span></button>
        <button class="lu-nav-item" id="luNavDrives" onclick="openAllDrives()" title="All Drives"><span data-lu-ico="layers" data-lu-size="18"></span><span>All Drives</span></button>
        <button class="lu-nav-item" id="luNavCloud" onclick="openCloudModal()" title="Cloud Storage"><span data-lu-ico="cloud-accounts" data-lu-size="18"></span><span>Cloud</span></button>
        <button class="lu-nav-item" id="luNavHogs" onclick="loadSpaceHogs()" title="Space Hogs"><span data-lu-ico="replay" data-lu-size="18"></span><span>Space Hogs</span></button>
        <button class="lu-nav-item" id="luNavScanner" onclick="openStorageScanner()" title="Tree Scanner"><span data-lu-ico="search" data-lu-size="18"></span><span>Scanner</span></button>
        <button class="lu-nav-item" id="luNavSettings" onclick="openSettingsModal()" title="Settings"><span data-lu-ico="settings" data-lu-size="18"></span><span>Settings</span></button>

        <div class="lu-sec-label">Paired Fleet</div>
        <div id="lumenRailHosts" style="display:flex;flex-direction:column;gap:2px"></div>

        <div class="lu-sec-label">Tools &amp; Panels</div>
        <div class="lu-tools-anchor" style="display:flex;flex-direction:column;gap:2px">
          <button class="lu-nav-item" onclick="openGatherModal()" title="Gather Wizard"><span data-lu-ico="spark" data-lu-size="18"></span><span>Gather</span></button>
          <button class="lu-nav-item" onclick="togglePane()" title="Folders Tree &amp; Drop Zones"><span data-lu-ico="menu" data-lu-size="18"></span><span>Folders</span></button>
          <button class="lu-nav-item" onclick="toggleSplitView()" title="Split View"><span data-lu-ico="stage" data-lu-size="18"></span><span>Split View</span></button>
          <button class="lu-nav-item" onclick="toggleInspector()" title="Inspector &amp; Queue"><span data-lu-ico="info" data-lu-size="18"></span><span>Inspector</span></button>
        </div>

        <div class="lu-rail-foot" title="Online">
          <span class="lu-nav-dot"></span>
          <span id="lumenRailFootText">Online · 0 B saved</span>
        </div>
      </div>
    </nav>

    <!-- Adjustable Left Panel: Devices, Cloud Tabs, Drives, Quick Folders, Folder Tree -->
    <aside class="tree-pane" id="treePane">
      <div id="treeHostHeader" style="display:flex;align-items:center;gap:6px">
        <div class="host-box" onclick="openDevicesModal()">
          <span id="activeHostIcon" style="font-size:11px;font-weight:800;color:var(--primary)">PC</span>
          <div style="min-width:0;flex:1">
            <div class="host-title" id="activeHostTitle">Connecting...</div>
            <div class="host-sub" id="activeHostSub">Local & Wi-Fi</div>
          </div>
          <span style="color:var(--muted);font-size:11px">Swap</span>
        </div>
        <button class="icon-btn" onclick="openAllDrives()" title="All Devices & Drives">All</button>
        <button class="icon-btn" onclick="openSettingsModal()" title="Settings">Set</button>
      </div>

      <div class="chip-row" id="hostSwitchRow"></div>
      <div class="cloud-box" id="cloudStripSection">
        <div class="cloud-hdr">
          <span>CLOUD & STORAGE APPS</span>
          <button class="mini-btn" onclick="openCloudModal()">+ Connect</button>
        </div>
        <div class="chip-row" id="cloudStripRow"></div>
      </div>
      <div class="cloud-box" id="dropZonesSection">
        <div class="cloud-hdr">
          <span>DROP ZONES</span>
          <div style="display:flex;gap:4px">
            <button class="mini-btn" onclick="openGatherModal()" title="Scan this device for folders with videos/pics (skipping empty/non-media folders) and move them into a Drop Zone">Gather</button>
            <button class="mini-btn" onclick="createAndPinDropZone()" title="Create a new folder and pin it here as a drag-and-drop target">+ New</button>
            <button class="mini-btn" onclick="pinCurrentDropZone()" title="Pin current folder here to drop files into">+ Pin</button>
          </div>
        </div>
        <div class="chip-row" id="dropZonesRow"></div>
      </div>
      <div class="chip-row" id="favStripRow" style="display:none"></div>
      <div class="chip-row" id="drivesStripRow"></div>
      <div class="chip-row" id="quickRow"></div>

      <div class="tree-sec-hdr" style="display:flex;align-items:center;justify-content:space-between;font-size:12px">
        <button class="mini-btn" id="treeUpBtn" onclick="goUp()">↑ Above</button>
        <span id="treeCurInfo" style="color:var(--muted);font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:110px"></span>
        <div style="display:flex;gap:4px">
          <button class="mini-btn" id="treeFilesBtn" onclick="toggleTreeFiles()" title="Show files in left bar when folder has no subfolders">Files</button>
          <button class="mini-btn" id="treeSortBtn" onclick="toggleTreeSort()">Size</button>
          <button class="mini-btn" onclick="rescanActive()">Rescan</button>
        </div>
      </div>

      <div class="tree-scroll" id="treeList"></div>
    </aside>
    <div class="resizer" id="leftResizer"></div>

    <!-- Center Main Media Browser -->
    <main class="main-pane" id="mainPane">
      <div class="topbar">
        <button class="pill-btn classic-only" onclick="togglePane()">Folders</button>
        <button class="pill-btn" id="topUpBtn" onclick="goUp()" title="Go to Above Folder (Backspace)">&#8593; Above</button>
        <button class="pill-btn classic-only" id="favCurBtn" onclick="toggleFavoriteCurrentFolder()" title="Pin folder to Cross-Device Favorites">☆ Favorite</button>
        <div class="crumbs" id="breadcrumbs"></div>
        <button class="pill-btn" id="selectModeBtn" onclick="toggleSelectMode()" title="Multi-Select Checkboxes">Select</button>
        <button class="pill-btn classic-only" id="splitToggleBtn" onclick="toggleSplitView()" title="Open/Close Split View">◫ Split View</button>
        <button class="pill-btn classic-only" onclick="createFolderHere()" title="New Folder">+ Folder</button>
        <button class="pill-btn classic-only" onclick="toggleGridPopover()" title="Grid Columns & Card Size">Grid / Cards</button>
        <button class="pill-btn" id="viewBtn" onclick="toggleViewMode()">Grid</button>
        <select class="input" id="sortSelect" onchange="changeSort(this.value)" style="padding:5px 9px">
          <option value="size:desc">Size ↓</option>
          <option value="size:asc">Size ↑</option>
          <option value="name:asc">Name A-Z</option>
          <option value="name:desc">Name Z-A</option>
          <option value="date:desc">Newest</option>
          <option value="duration:desc">Longest</option>
          <option value="type:asc">Type</option>
        </select>
        <button class="pill-btn classic-only" id="inspBtn" onclick="toggleInspector()" title="Details Panel">Inspector</button>
        <button class="pill-btn lumen-only" id="lumenToolsBtn" onclick="toggleLumenToolsMenu(event)">Tools &#9662;</button>
        <label class="pill-btn primary classic-only" style="cursor:pointer">
          <input type="file" id="uploadInput" multiple style="display:none" onchange="uploadLocalFiles(this.files)"/>
          + Upload
        </label>
      </div>
      <div class="lu-tools-pop" id="lumenToolsPopover">
        <button onclick="closeLumenToolsMenu();toggleGlobalSearchMode()"><span>Search All Drives</span><span class="state-tag" id="luToolGlobal">Off</span></button>
        <button onclick="closeLumenToolsMenu();openOrganizeModal()"><span>Auto-Group Folder</span><span class="state-tag">Open</span></button>
        <button onclick="closeLumenToolsMenu();openFolderDuplicatesModal()"><span>Find Duplicates</span><span class="state-tag">Scan</span></button>
        <button onclick="closeLumenToolsMenu();toggleRecursive()"><span>Include Subfolders</span><span class="state-tag" id="luToolRec">Off</span></button>
        <button onclick="closeLumenToolsMenu();toggleFolderEditsRouting()"><span>Save Edits to Subfolder</span><span class="state-tag" id="luToolEdits">Off</span></button>
        <button onclick="closeLumenToolsMenu();createFolderHere()"><span>New Folder</span><span class="state-tag">+</span></button>
        <button onclick="closeLumenToolsMenu();toggleFavoriteCurrentFolder()"><span>Pin Current Folder</span><span class="state-tag">☆</span></button>
        <button onclick="closeLumenToolsMenu();toggleGridPopover()"><span>Grid &amp; Card Layout</span><span class="state-tag">Tune</span></button>
        <button onclick="closeLumenToolsMenu();toggleSplitView()"><span>Split View</span><span class="state-tag">Dual</span></button>
        <button onclick="closeLumenToolsMenu();toggleInspector()"><span>Inspector &amp; Queue</span><span class="state-tag">Side</span></button>
        <button onclick="closeLumenToolsMenu();togglePane()"><span>Folders &amp; Drop Zones</span><span class="state-tag">Tree</span></button>
        <button onclick="closeLumenToolsMenu();openDevicesModal()"><span>Pair Devices (Wi-Fi)</span><span class="state-tag">LAN</span></button>
        <button onclick="closeLumenToolsMenu();openUpdatesModal()"><span>Updates &amp; Changelog</span><span class="state-tag">v1.8.4</span></button>
      </div>

      <div class="search-row">
        <input class="input" id="searchBox" placeholder="Search files... (Ctrl+F, or click All Drives)" oninput="onSearchInput()" onkeydown="if(event.key==='Enter'&&state.globalSearch){runGlobalSearch()}" style="flex:1;min-width:170px"/>
        <button class="chip" id="globalSearchChip" onclick="toggleGlobalSearchMode()" title="Search across ALL drives on this device (or all paired devices)">🌐 All Drives</button>
        <button class="chip" onclick="openOrganizeModal()" title="Auto-group loose files in this folder by Creator/Prefix, Month, or Type">✨ Auto-Group</button>
        <button class="chip" onclick="openFolderDuplicatesModal()" title="Scan this folder &amp; subfolders for duplicate videos and pics">👯 Find Duplicates</button>
        <button class="chip" id="recursiveChip" onclick="toggleRecursive()">Include Subfolders: Off</button>
        <button class="chip" id="editsFolderChip" onclick="toggleFolderEditsRouting()" title="When ON, edited videos in this folder save into an Edits subfolder">Edits Folder: Off</button>
        <div class="chip-row" id="filterRow" style="flex:0 1 auto"></div>
      </div>

      <div class="browser-scroll" id="browserArea"></div>

      <!-- Quick Grid / Card Customizer Popover -->
      <div class="popover" id="gridPopover">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <strong style="font-size:13px">Grid & Card Layout</strong>
          <button class="mini-btn" onclick="toggleGridPopover(false)">Close</button>
        </div>
        <div>
          <div style="display:flex;justify-content:space-between;font-size:12px"><span>Columns</span><b id="popColsLbl">Auto</b></div>
          <input type="range" id="popColsRange" min="0" max="8" step="1" value="0" oninput="setPref('gridCols', Number(this.value))" style="width:100%"/>
        </div>
        <div id="popMinWrap">
          <div style="display:flex;justify-content:space-between;font-size:12px"><span>Auto Card Width</span><b id="popWidthLbl">195 px</b></div>
          <input type="range" id="popWidthRange" min="130" max="340" step="10" value="195" oninput="setPref('cardMinPx', Number(this.value))" style="width:100%"/>
        </div>
        <div>
          <span style="font-size:11px;color:var(--muted)">Thumbnail Aspect</span>
          <div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:4px" id="popAspectChips"></div>
        </div>
        <label style="display:flex;justify-content:space-between;font-size:12px"><span>Compact List Density</span><input type="checkbox" id="popCompactChk" onchange="setPref('compactList', this.checked)"/></label>
        <label style="display:flex;justify-content:space-between;font-size:12px"><span>Hover Video Storyboard Scrub</span><input type="checkbox" id="popHoverSbChk" onchange="setPref('hoverStoryboard', this.checked)"/></label>
        <label style="display:flex;justify-content:space-between;font-size:12px"><span>Start at Scrubbed Part on Click</span><input type="checkbox" id="popClickScrubJumpChk" onchange="setPref('clickScrubJump', this.checked)"/></label>
      </div>

      <!-- Multi-Select Action Bar -->
      <div class="sel-bar" id="selBar" style="flex-wrap:wrap">
        <strong id="selCount" style="font-size:13px">0 selected</strong>
        <button class="mini-btn" onclick="selectAllFiles()">All</button>
        <button class="mini-btn" onclick="invertSelection()">Invert</button>
        <span style="flex:1"></span>
        <button class="pill-btn" onclick="openTransferModal(getSelectedFiles(), true)">Move To...</button>
        <button class="pill-btn" onclick="openTransferModal(getSelectedFiles(), false)">Copy To...</button>
        <button class="pill-btn" onmousedown="startNativeExternalDrag(event, Array.from(state.selected))" onclick="copyFilesToWindowsClipboard(state.activeHostId, Array.from(state.selected))" title="Drag onto Dropbox/Explorer or click to Copy to Windows Clipboard (Ctrl+C)">⤢ Drag / Copy App</button>
        <button class="pill-btn" onclick="openOptimizeSelected('compress')">Compress</button>
        <button class="pill-btn" onclick="openOptimizeSelected('upscale')">Upscale</button>
        <button class="pill-btn" id="mergeSelBtn" style="display:none" onclick="mergeSelectedVideos()">🎞 Merge Videos</button>
        <button class="pill-btn" onclick="backupSelectionToGDrive()">Google Drive</button>
        <button class="pill-btn danger" onclick="deletePaths(Array.from(state.selected), false)">♻ Recycle</button>
        <button class="pill-btn danger" onclick="deletePaths(Array.from(state.selected), true)">✕ Delete Forever</button>
        <button class="pill-btn" onclick="clearSelection()">Clear</button>
      </div>
    </main>

    <!-- Adjustable Split View Dual-Pane Browser -->
    <div class="resizer" id="splitResizer" style="display:none"></div>
    <section class="main-pane split-pane" id="splitPane" style="display:none">
      <div class="split-hdr">
        <strong style="font-size:12px;color:var(--primary)">◫ Split</strong>
        <select class="input" id="splitHostSelect" onchange="openInSplitView(this.value)" style="padding:4px 7px;font-size:11px;max-width:140px"></select>
        <button class="mini-btn" id="splitUpBtn" onclick="splitGoUp()">↑ Up</button>
        <button class="mini-btn" onclick="createSplitFolderHere()">+ Folder</button>
        <button class="mini-btn" id="splitViewBtn" onclick="toggleSplitViewMode()">Grid</button>
        <select class="input" id="splitSortSelect" onchange="changeSplitSort(this.value)" style="padding:4px 7px;font-size:11px">
          <option value="size:desc">Size ↓</option>
          <option value="size:asc">Size ↑</option>
          <option value="name:asc">Name A-Z</option>
          <option value="name:desc">Name Z-A</option>
          <option value="date:desc">Newest</option>
          <option value="date:asc">Oldest</option>
        </select>
        <span style="flex:1"></span>
        <button class="mini-btn" onclick="closeSplitView()">✕</button>
      </div>
      <div class="split-hdr" style="padding:5px 8px">
        <input class="input" id="splitSearchBox" placeholder="Search split folder..." oninput="onSplitSearchInput()" style="flex:1;min-width:105px;padding:4px 8px;font-size:11px"/>
        <div class="chip-row" id="splitFilterRow" style="flex-wrap:nowrap"></div>
      </div>
      <div class="chip-row" id="splitRootsStrip" style="flex:0 0 auto"></div>
      <div class="crumbs" id="splitCrumbs" style="flex:0 0 auto"></div>
      <div class="split-hdr" id="splitActionBar" style="padding:4px 8px;background:var(--card)"></div>
      <div class="browser-scroll" id="splitBrowserArea" style="padding-bottom:16px"></div>
    </section>

    <!-- Adjustable Right Details / Info + Bottom Job Queue Panel -->
    <div class="resizer" id="rightResizer"></div>
    <aside class="insp-pane" id="inspPane">
      <div class="insp-hdr">
        <strong style="font-size:13px">Info & Queue</strong>
        <span class="mini-btn" id="inspQueueBadge" style="display:none;border-color:var(--primary);color:var(--primary)" onclick="toggleQueueDock(false)">0 Active</span>
        <span style="flex:1"></span>
        <button class="mini-btn" onclick="toggleInspector(false)">Hide</button>
      </div>
      <div class="insp-scroll" id="inspBody" style="font-size:12px;color:var(--muted)">Click or select a file to inspect codec, resolution, size, and quick edit tools.</div>
      <div class="queue-dock" id="queueDock">
        <div class="queue-dock-hdr" onclick="toggleQueueDock()">
          <strong style="font-size:11px;letter-spacing:.2px" id="queueDockTitle">Render Queue (0)</strong>
          <span id="queueDockPct" style="font-size:11px;color:var(--primary);font-weight:700"></span>
          <span style="flex:1"></span>
          <button class="mini-btn" onclick="event.stopPropagation();clearDoneJobs()" title="Clear finished items">Clear</button>
          <span id="queueFoldArrow" style="font-size:10px;color:var(--muted)">▾</span>
        </div>
        <div class="queue-list" id="queueList">
          <div style="font-size:11px;color:var(--muted);padding:4px">No queued tasks yet. Edits, compressions, and upscales automatically appear here with live progress.</div>
        </div>
      </div>
    </aside>
  </div>

  <!-- Subtle Status Footer -->
  <footer class="footer-bar">
    <span id="footerLeft" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Ready</span>
    <span id="footerJobChip" style="display:none;cursor:pointer;color:var(--primary);font-weight:700" onclick="openQueueInspector()"></span>
    <span id="footerRight" style="cursor:pointer;white-space:nowrap" onclick="openSettingsModal()">Wi-Fi Companion</span>
  </footer>
</div>

<!-- Full-Screen All Devices & Drives Dashboard -->
<div class="overlay" id="allDrivesOverlay">
  <div class="dialog-hdr" style="background:var(--panel)">
    <div>
      <strong style="font-size:18px">All Connected Devices, Cloud & Drives</strong>
      <div id="allDrivesSummary" style="font-size:12px;color:var(--muted)">Scanning devices...</div>
    </div>
    <div style="display:flex;gap:8px">
      <button class="pill-btn" onclick="refreshAllDrives()">Refresh</button>
      <button class="pill-btn" onclick="openCloudModal()">+ Connect Cloud / Storage</button>
      <button class="pill-btn primary" onclick="openDevicesModal()">+ Pair Device</button>
      <button class="pill-btn" onclick="closeOverlay('allDrivesOverlay')">Close</button>
    </div>
  </div>
  <div id="allDrivesBody" style="flex:1;overflow-y:auto;padding:18px;max-width:1200px;width:100%;margin:0 auto;display:flex;flex-direction:column;gap:14px"></div>
</div>

<!-- Full-PC Storage Tree Size Scanner Overlay -->
<div class="overlay" id="scannerOverlay">
  <div class="dialog-hdr" style="background:var(--panel);flex-wrap:wrap;gap:8px">
    <div style="flex:1;min-width:200px">
      <strong style="font-size:18px">Storage Tree Scanner</strong>
      <div id="scannerSummary" style="font-size:12px;color:var(--muted)">Inspect folder &amp; file sizes across every drive • Expand folders to view, open, move, or delete files &amp; subfolders</div>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      <button class="pill-btn" onclick="rescanScannerAll()">↻ Deep Rescan All Drives</button>
      <button class="pill-btn" onclick="closeOverlay('scannerOverlay')">Close</button>
    </div>
  </div>
  <div id="scannerBody" style="flex:1;overflow-y:auto;padding:16px;max-width:1200px;width:100%;margin:0 auto;display:flex;flex-direction:column;gap:8px"></div>
</div>

<!-- VLC-Rival Cinema Video Player & CapCut-Style Studio -->
<div class="overlay" id="videoOverlay">
  <div class="hud-top" id="vidHudTop">
    <div style="min-width:0;flex:1">
      <strong id="vidTitle" style="font-size:14px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Video</strong>
      <div id="vidMeta" style="font-size:11px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap"></div>
    </div>
    <span class="mini-btn" id="vidCodecBadge" style="background:rgba(0,0,0,.65)">HD</span>
    <div class="cc-size-pills studio-only" title="Quick Preview Window Size (or drag splitter bars)">
      <span style="font-size:10px;color:var(--muted);padding:0 4px">Preview</span>
      <button type="button" class="cc-size-btn" onclick="setStudioPreviewSize('sm')">S</button>
      <button type="button" class="cc-size-btn" onclick="setStudioPreviewSize('md')">M</button>
      <button type="button" class="cc-size-btn active" onclick="setStudioPreviewSize('lg')">L</button>
      <button type="button" class="cc-size-btn" onclick="setStudioPreviewSize('max')">MAX</button>
    </div>
    <button class="pill-btn studio-only" id="studioInspToggleBtn" onclick="toggleStudioInspector()" title="Hide/Show Right Inspector Panel to widen preview">◫ Panel</button>
    <button class="pill-btn" onclick="openInPopoutPlayer(state.activeFile?.path||'', state.activeFileHostId||state.activeHostId)" title="Open in minimalist floating MPC-HC-style player">⤢ Pop-Out</button>
    <button class="pill-btn" id="vidVlcBtn" onclick="openInExternalPlayer()" title="Open in VLC / System Player">VLC</button>
    <button class="pill-btn" onclick="toggleCropOverlay(event)" id="cropTopBtn">Crop (C)</button>
    <button class="pill-btn" onclick="toggleCropPreview(event)" id="cropPreviewBtn" title="Preview cropped & cut area">Preview Crop (P)</button>
    <button class="pill-btn primary" id="studioTopToggleBtn" onclick="toggleStudioDrawer()">Cut &amp; Edit Studio</button>
    <button class="pill-btn non-studio-only" onclick="openOptimizeModal([state.activeFile],'compress')">Compress</button>
    <button class="pill-btn non-studio-only" onclick="openOptimizeModal([state.activeFile],'upscale')">Upscale</button>
    <button class="pill-btn" onclick="takeVideoSnapshot()" title="Save Frame PNG">Snapshot</button>
    <button class="pill-btn non-studio-only" onclick="openTransferModal([state.activeFile], true)">Move</button>
    <button class="pill-btn danger non-studio-only" onclick="deleteSingleOverlayFile(false)">♻ Recycle</button>
    <button class="pill-btn danger non-studio-only" onclick="deleteSingleOverlayFile(true)">✕ Del Forever</button>
    <button class="pill-btn primary studio-only" onclick="setStudioTab('export')" title="Jump to Export Panel">Export</button>
    <button class="pill-btn" onclick="closeVideoOverlay()">Close (Esc)</button>
  </div>
  <div class="win-progress" id="vidBufferBar" style="position:absolute;top:48px;left:0;right:0;z-index:12"><div class="win-progress-fill" id="vidBufferFill"></div></div>

  <!-- Upper Split Zone: Huge Resizable Preview Window + CapCut Right Inspector -->
  <div class="capcut-upper" id="capcutUpper">
    <div class="cinema-wrap" id="cinemaWrap" ondblclick="toggleCinemaFullscreen()">
      <div class="crop-preview-badge" id="cropPreviewBadge" onclick="toggleCropPreview(event)">
        <span>Previewing Cropped Output</span>
        <span style="text-decoration:underline">Edit Handles</span>
      </div>
      <div class="vid-scrub-hud" id="vidScrubHud">0:00.0</div>

      <div class="video-box" id="videoBox">
        <div class="video-stage" id="videoStage">
          <video id="vidEl" playsinline crossorigin="anonymous"></video>
          <img id="vidScrubPreview" class="vid-scrub-preview" alt=""/>
        </div>
        <!-- Interactive Visual Crop Box Directly On Oriented Video -->
        <div class="crop-layer" id="cropLayer">
          <div class="crop-shade" id="csTop"></div>
          <div class="crop-shade" id="csBot"></div>
          <div class="crop-shade" id="csLeft"></div>
          <div class="crop-shade" id="csRight"></div>
          <div class="crop-rect" id="cropRect">
            <div class="crop-grid-v1"></div><div class="crop-grid-v2"></div>
            <div class="crop-grid-h1"></div><div class="crop-grid-h2"></div>
            <div class="crop-readout" id="cropReadout">Crop</div>
            <div class="ch ch-nw" data-h="nw"></div><div class="ch ch-n" data-h="n"></div><div class="ch ch-ne" data-h="ne"></div>
            <div class="ch ch-w" data-h="w"></div><div class="ch ch-e" data-h="e"></div>
            <div class="ch ch-sw" data-h="sw"></div><div class="ch ch-s" data-h="s"></div><div class="ch ch-se" data-h="se"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="studio-v-splitter" id="studioVertSplitter" title="Drag to resize Preview vs Inspector"></div>

    <!-- CapCut Right Inspector Sidebar (Tabbed) -->
    <aside class="studio-inspector" id="studioInspector">
      <div class="cc-tabs">
        <button type="button" class="cc-tab active" data-cctab="adjust" onclick="setStudioTab('adjust')">Adjust</button>
        <button type="button" class="cc-tab" data-cctab="crop" onclick="setStudioTab('crop')">Crop</button>
        <button type="button" class="cc-tab" data-cctab="audio" onclick="setStudioTab('audio')">Speed/Audio</button>
        <button type="button" class="cc-tab" data-cctab="export" onclick="setStudioTab('export')">Export</button>
      </div>

      <!-- Adjust & Color Tab -->
      <div class="cc-panel active" id="ccPanelAdjust">
        <div class="cc-group-label">Filter Presets</div>
        <div class="cc-preset-grid">
          <button type="button" class="cc-preset" onclick="applyStudioColorPreset('original')">Original</button>
          <button type="button" class="cc-preset" onclick="applyStudioColorPreset('brighten')">Brighten</button>
          <button type="button" class="cc-preset" onclick="applyStudioColorPreset('vivid')">Vivid</button>
          <button type="button" class="cc-preset" onclick="applyStudioColorPreset('punch')">Punch</button>
          <button type="button" class="cc-preset" onclick="applyStudioColorPreset('moody')">Moody</button>
          <button type="button" class="cc-preset" onclick="applyStudioColorPreset('bw')">B&amp;W</button>
        </div>

        <div class="cc-group-label">Color Adjustments (Exact Render Match)</div>
        <div class="cc-slider-card" title="Multiplicative RGB brightness — matches CSS preview & FFmpeg render 1:1 (double-click to reset)">
          <div class="cc-slider-hdr"><span>Brightness</span><b id="editBrightVal">0%</b></div>
          <input type="range" class="cc-slider" id="editBrightness" min="-0.5" max="0.5" step="0.01" value="0" oninput="applyLiveColorPreview()" ondblclick="this.value='0';applyLiveColorPreview()"/>
        </div>
        <div class="cc-slider-card" title="Mid-gray contrast multiplier matching CSS & FFmpeg render (double-click to reset)">
          <div class="cc-slider-hdr"><span>Contrast</span><b id="editContrastVal">1.00x</b></div>
          <input type="range" class="cc-slider" id="editContrast" min="0.5" max="1.8" step="0.02" value="1" oninput="applyLiveColorPreview()" ondblclick="this.value='1';applyLiveColorPreview()"/>
        </div>
        <div class="cc-slider-card" title="Rec.709 saturation matching CSS & FFmpeg render (double-click to reset)">
          <div class="cc-slider-hdr"><span>Saturation</span><b id="editSatVal">1.00x</b></div>
          <input type="range" class="cc-slider" id="editSaturation" min="0" max="2" step="0.05" value="1" oninput="applyLiveColorPreview()" ondblclick="this.value='1';applyLiveColorPreview()"/>
        </div>
        <div class="cc-slider-card" title="FFmpeg CAS sharpen strength applied on render (double-click to reset)">
          <div class="cc-slider-hdr"><span>Sharpen (CAS)</span><b id="editSharpenVal">0.0</b></div>
          <input type="range" class="cc-slider" id="editSharpen" min="0" max="1" step="0.1" value="0" oninput="applyLiveColorPreview()" ondblclick="this.value='0';applyLiveColorPreview()"/>
        </div>
        <button type="button" class="pill-btn" onclick="resetColorStudio()">↺ Reset All Color</button>

        <div class="cc-group-label">Restore &amp; Transitions</div>
        <label class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between;cursor:pointer">
          <span style="font-size:12px">Deband (Smooth Gradients)</span><input type="checkbox" id="editDeband"/>
        </label>
        <label class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between;cursor:pointer">
          <span style="font-size:12px">Stabilize (Deshake)</span><input type="checkbox" id="editStabilize"/>
        </label>
        <div class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between">
          <span style="font-size:12px">Fade In / Out</span>
          <select class="input" id="editFadeSec" style="padding:3px 6px;font-size:11px">
            <option value="0">Off</option>
            <option value="0.5">0.5s</option>
            <option value="1.0">1.0s</option>
            <option value="2.0">2.0s</option>
          </select>
        </div>
      </div>

      <!-- Crop & Transform Tab -->
      <div class="cc-panel" id="ccPanelCrop">
        <div class="cc-group-label">Crop Frame</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          <button class="pill-btn primary" id="cropToggleBtn" onclick="toggleCropOverlay(event)" style="flex:1">Enable Crop Box</button>
          <button class="pill-btn" id="studioCropPreviewBtn" onclick="toggleCropPreview(event)">Preview (P)</button>
        </div>
        <div class="cc-group-label">Aspect Ratio Presets</div>
        <div class="cc-preset-grid">
          <button type="button" class="cc-preset" onclick="applyCropPreset(null)">Free</button>
          <button type="button" class="cc-preset" onclick="applyCropPreset(9/16)">9:16 TikTok</button>
          <button type="button" class="cc-preset" onclick="applyCropPreset(16/9)">16:9 Wide</button>
          <button type="button" class="cc-preset" onclick="applyCropPreset(1)">1:1 Square</button>
          <button type="button" class="cc-preset" onclick="applyCropPreset(4/3)">4:3</button>
          <button type="button" class="cc-preset" onclick="resetCrop()">Reset</button>
        </div>
        <div class="cc-group-label">Transform &amp; Orientation</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          <button class="pill-btn" onclick="cycleRotate()" id="rotBtn" style="flex:1">↻ Rot: 0°</button>
          <button class="pill-btn" onclick="toggleTransformFlag('flipH')" id="flipHBtn">Flip H</button>
          <button class="pill-btn" onclick="toggleTransformFlag('flipV')" id="flipVBtn">Flip V</button>
        </div>
      </div>

      <!-- Speed & Audio Tab -->
      <div class="cc-panel" id="ccPanelAudio">
        <div class="cc-group-label">Clip Speed</div>
        <select class="input" id="editOutSpeed" style="padding:7px 9px;font-size:12px" title="Export Video Speed">
          <option value="0.5">0.5x Slow Motion</option>
          <option value="1" selected>1.0x Normal Speed</option>
          <option value="1.25">1.25x Faster</option>
          <option value="1.5">1.5x Faster</option>
          <option value="2">2.0x Double Speed</option>
        </select>

        <div class="cc-group-label">Audio Track</div>
        <button class="pill-btn" onclick="toggleTransformFlag('muteOut')" id="muteOutBtn">Mute Audio: No</button>
        <label class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between;cursor:pointer">
          <span style="font-size:12px">Normalize Loudness (Loudnorm)</span><input type="checkbox" id="editNormAudio"/>
        </label>

        <div class="cc-group-label">Quick Extract &amp; GIF</div>
        <div style="display:flex;gap:6px;align-items:center">
          <select class="input" id="editAudioFmt" style="padding:6px 8px;font-size:12px;width:82px" title="Audio output format">
            <option value="mp3" selected>MP3</option>
            <option value="m4a">M4A</option>
          </select>
          <button class="pill-btn" style="flex:1" onclick="queueExtractAudio(state.activeFile, state.activeFileHostId||state.activeHostId, true)" title="Extract trimmed Audio">🎵 Extract Audio</button>
        </div>
        <button class="pill-btn" onclick="queueExportGif(state.activeFile, state.activeFileHostId||state.activeHostId, true)" title="Export trimmed & cropped Animated GIF">🎞 Export Selection as GIF</button>
      </div>

      <!-- Export Tab -->
      <div class="cc-panel" id="ccPanelExport">
        <div class="cc-group-label">Encoding Quality</div>
        <select class="input" id="editQualityMode" style="padding:7px 9px;font-size:12px">
          <option value="lossless">Auto (Lossless Copy if no Effects)</option>
          <option value="compress">Compress / Re-encode H.264</option>
        </select>
        <div class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between">
          <span style="font-size:12px">Quality CRF (16 best – 32 smallest)</span>
          <input type="number" id="editCrf" min="16" max="32" value="22" class="input" style="width:58px;padding:4px 6px"/>
        </div>

        <div class="cc-group-label">Save Destination</div>
        <select class="input" id="editSaveMode" style="padding:7px 9px;font-size:12px">
          <option value="overwrite">Save Over Original</option>
          <option value="copy">Save as Copy (_edited.mp4)</option>
        </select>
        <select class="input" id="studioExecTarget" style="padding:7px 9px;font-size:12px;display:none" title="Choose which computer runs the FFmpeg encode"></select>
        <label class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between;cursor:pointer" title="Save edited video into an Edits subfolder inside this folder">
          <span style="font-size:12px">Save into Edits\ subfolder</span><input type="checkbox" id="editToEditsFolder" onchange="toggleFolderEditsRouting(this.checked)"/>
        </label>
        <label class="cc-slider-card" style="flex-direction:row;align-items:center;justify-content:space-between;cursor:pointer">
          <span style="font-size:12px">Recycle Original</span><input type="checkbox" id="editRecycle"/>
        </label>

        <div id="studioProgressBox" style="display:none;background:var(--card);border:1px solid var(--primary);border-radius:10px;padding:9px 10px;gap:8px;align-items:center">
          <strong style="font-size:11px;color:var(--primary)" id="studioProgLabel">Rendering...</strong>
          <div class="job-prog-track" style="flex:1"><div class="job-prog-fill" id="studioProgFill" style="width:4%"></div></div>
          <span id="studioProgPct" style="font-size:11px;font-weight:700">0%</span>
          <button class="mini-btn" onclick="cancelActiveStudioJob()">Cancel</button>
        </div>

        <div style="display:flex;flex-direction:column;gap:7px;margin-top:4px">
          <button class="pill-btn primary" id="exportEditBtn" onclick="executeStudioEdit(false)" style="padding:10px;font-size:13px">Render &amp; Save Edit</button>
          <button class="pill-btn" id="studioQueueBtn" onclick="executeStudioEdit(true)">+ Add to Render Queue</button>
          <button class="pill-btn" onclick="openOptimizeModal([state.activeFile],'compress')">Open Optimizer / Compressor</button>
          <button class="pill-btn" onclick="openOptimizeModal([state.activeFile],'upscale')">Open Upscaler / Enhancer</button>
        </div>
      </div>
    </aside>
  </div>

  <!-- Horizontal Drag Splitter to resize Preview vs Timeline -->
  <div class="studio-h-splitter" id="studioHorizSplitter" title="Drag up/down to make the Preview Window as big as you want"></div>

  <!-- Custom Transport HUD -->
  <div class="hud-bottom" id="vidHudBottom">
    <div class="timeline-wrap" id="vidTimeline">
      <div class="timeline-thumb-tip" id="vidTip">
        <div class="sb-tip-img" id="vidTipImg"></div>
        <span id="vidTipTime" style="font-size:10px;font-weight:700">0:00</span>
      </div>
      <div class="timeline-track">
        <div class="timeline-buf" id="vidBuf"></div>
        <div class="timeline-ab" id="vidAbBar"></div>
        <div class="timeline-fill" id="vidFill"></div>
      </div>
    </div>

    <div style="display:flex;align-items:center;gap:7px;flex-wrap:wrap">
      <button class="mini-btn" onclick="stepVideo(-1)">Prev</button>
      <button class="mini-btn" onclick="nudgeFrame(-1)" title="Previous Frame (,)">-1f</button>
      <button class="mini-btn" onclick="seekVideoRel(-prefs.seekStep)" id="seekBackBtn">-10s</button>
      <button class="pill-btn primary" id="playPauseBtn" onclick="togglePlay()">Play</button>
      <button class="mini-btn" onclick="seekVideoRel(prefs.seekStep)" id="seekFwdBtn">+10s</button>
      <button class="mini-btn" onclick="nudgeFrame(1)" title="Next Frame (.)">+1f</button>
      <button class="mini-btn" onclick="stepVideo(1)">Next</button>

      <span id="vidTimeCode" style="font-size:12px;font-family:Consolas,monospace;margin:0 4px">00:00.0 / 00:00.0</span>

      <span style="flex:1"></span>

      <button class="mini-btn" id="abLoopBtn" onclick="toggleAbLoop()">A-B Loop: Off</button>
      <button class="mini-btn" id="vidEndModeBtn" onclick="cycleVidEndMode()" title="When video ends: Off, Loop Video, or Auto-Next">End: Off</button>
      <button class="mini-btn" onclick="cycleRotate()" id="hudRotBtn" title="Rotate 90°">Rot 0°</button>
      <select class="input" id="vidAspectSelect" onchange="setVideoAspect(this.value)" style="padding:3px 7px;font-size:11px" title="Video Aspect">
        <option value="auto">Aspect: Auto</option>
        <option value="9-16">9:16 Vertical</option>
        <option value="16-9">16:9 Wide</option>
        <option value="4-3">4:3</option>
        <option value="1-1">1:1 Square</option>
      </select>
      <select class="input" id="vidFitSelect" onchange="setVideoFit(this.value)" style="padding:3px 7px;font-size:11px" title="Scale Mode">
        <option value="contain">Fit</option>
        <option value="cover">Fill (Zoom)</option>
        <option value="fill">Stretch</option>
      </select>
      <select class="input" id="vidSpeed" onchange="setVidSpeed(this.value)" style="padding:3px 7px;font-size:11px">
        <option value="0.25">0.25x</option><option value="0.5">0.5x</option><option value="0.75">0.75x</option>
        <option value="1" selected>1.0x</option><option value="1.25">1.25x</option><option value="1.5">1.5x</option>
        <option value="2">2.0x</option><option value="3">3.0x</option><option value="4">4.0x</option>
      </select>
      <button class="mini-btn" id="muteBtn" onclick="toggleMute()">Vol</button>
      <input type="range" id="volRange" min="0" max="200" step="5" value="100" oninput="setVolumePct(Number(this.value))" style="width:85px"/>
      <span id="volLbl" style="font-size:11px;width:36px">100%</span>
      <button class="mini-btn" onclick="toggleCinemaFullscreen()" title="Fullscreen (F)">Full</button>
    </div>
  </div>

  <!-- CapCut Bottom Multi-Cut Timeline Dock -->
  <div class="studio-drawer" id="studioDrawer">
    <div class="cc-tl-bar">
      <button class="mini-btn" onclick="splitStudioCutAtPlayhead()" style="border-color:var(--primary);color:var(--primary)" title="Split current cut at playhead">✂ Split</button>
      <button class="mini-btn" onclick="setTrimFromPlayhead(true)">Set In ([)</button>
      <button class="mini-btn" onclick="setTrimFromPlayhead(false)">Set Out (])</button>
      <button class="mini-btn" onclick="nudgeTrim(true,-0.5)">In -0.5s</button>
      <button class="mini-btn" onclick="nudgeTrim(true,0.5)">In +0.5s</button>
      <button class="mini-btn" onclick="nudgeTrim(false,-0.5)">Out -0.5s</button>
      <button class="mini-btn" onclick="nudgeTrim(false,0.5)">Out +0.5s</button>
      <button class="mini-btn" onclick="addStudioCut()" style="border-color:var(--primary);color:var(--primary)">+ Add Cut</button>
      <button class="mini-btn" onclick="previewTrim()" style="border-color:var(--primary);color:var(--primary)">▶ Preview Cut &amp; Crop</button>
      <span style="flex:1"></span>
      <span class="mini-btn" id="trimEstLbl">Full clip</span>
    </div>

    <div class="sb-strip" id="sbStrip">
      <div class="sb-frames" id="sbFrames" onclick="seekFromStoryboard(event)">
        <div class="sb-row" id="sbCells"></div>
        <div class="trim-mask-l" id="trimMaskL"></div>
        <div class="trim-mask-r" id="trimMaskR"></div>
      </div>
      <div class="trim-window" id="trimActiveWin"></div>
      <div class="trim-playhead" id="trimPlayhead"></div>
      <div class="trim-handle" id="trimHandleL" data-trim="in" title="Drag Cut Start (In)">
        <span class="trim-handle-tag" id="trimTagL">0:00.0</span>
      </div>
      <div class="trim-handle" id="trimHandleR" data-trim="out" title="Drag Cut End (Out)">
        <span class="trim-handle-tag" id="trimTagR">0:00.0</span>
      </div>
    </div>

    <div id="studioCutPills" class="dv-cut-pills"></div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
      <div>
        <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)"><span>Cut Start (In)</span><b id="inLbl">0:00.0</b></div>
        <input type="range" id="inRange" min="0" max="100" step="0.05" value="0" style="width:100%" oninput="onTrimSlider()" onchange="autoPreviewCut()"/>
      </div>
      <div>
        <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)"><span>Cut End (Out)</span><b id="outLbl">0:00.0</b></div>
        <input type="range" id="outRange" min="0" max="100" step="0.05" value="100" style="width:100%" oninput="onTrimSlider()" onchange="autoPreviewCut()"/>
      </div>
    </div>
  </div>
</div>

<!-- Image Lightbox & Cut/Edit Studio Overlay -->
<div class="overlay" id="imageOverlay">
  <div class="dialog-hdr" style="background:var(--panel);padding:10px 16px;flex-wrap:wrap;gap:8px">
    <div style="flex:1;min-width:160px;display:flex;align-items:center;gap:8px">
      <strong id="imgTitle" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Image</strong>
      <span class="chip" id="imgDimBadge" style="font-size:10px;padding:2px 8px"></span>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap">
      <button class="pill-btn" onclick="stepImage(-1)">Prev</button>
      <button class="pill-btn" onclick="stepImage(1)">Next</button>
      <button class="pill-btn" id="imgCropTopBtn" onclick="toggleImgCropBox()">Crop Box</button>
      <button class="pill-btn" id="imgPreviewCropBtn" onclick="toggleImgCropPreview()">Preview Crop</button>
      <button class="pill-btn primary" id="imgStudioToggleBtn" onclick="toggleImgStudioDrawer()">Cut &amp; Edit Studio</button>
      <button class="pill-btn" onclick="openOptimizeModal([state.activeFile],'compress',state.activeFileHostId||state.activeHostId)">Compress</button>
      <button class="pill-btn" onclick="openOptimizeModal([state.activeFile],'upscale',state.activeFileHostId||state.activeHostId)">Upscale</button>
      <button class="pill-btn" onclick="openTransferModal([state.activeFile], true, state.activeFileHostId||state.activeHostId)">Move</button>
      <button class="pill-btn danger" onclick="deleteSingleOverlayFile(false)">♻ Recycle</button>
      <button class="pill-btn danger" onclick="deleteSingleOverlayFile(true)">✕ Del Forever</button>
      <button class="pill-btn" onclick="closeOverlay('imageOverlay')">Close</button>
    </div>
  </div>
  <div class="cinema-wrap" id="imgCinemaWrap" style="position:relative;overflow:hidden">
    <img id="imgEl" onload="onImgStudioLoaded()" style="max-width:100%;max-height:100%;object-fit:contain;transition:transform .14s ease"/>
    <div class="crop-layer" id="imgCropLayer">
      <div class="crop-box" id="imgCropBox">
        <div class="crop-dim-tag" id="imgCropDimTag">100% × 100%</div>
        <div class="crop-h tl" data-dir="tl"></div><div class="crop-h tr" data-dir="tr"></div>
        <div class="crop-h bl" data-dir="bl"></div><div class="crop-h br" data-dir="br"></div>
        <div class="crop-h tm" data-dir="tm"></div><div class="crop-h bm" data-dir="bm"></div>
        <div class="crop-h ml" data-dir="ml"></div><div class="crop-h mr" data-dir="mr"></div>
      </div>
    </div>
  </div>
  <div class="studio-drawer" id="imgStudioDrawer">
    <div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center">
      <strong style="font-size:11px;color:var(--primary)">Crop &amp; Transform:</strong>
      <button class="mini-btn" id="imgCropToggleBtn" onclick="toggleImgCropBox()">Enable Crop Box</button>
      <button class="mini-btn" id="imgCropPrevBtn" onclick="toggleImgCropPreview()">Preview Cropped</button>
      <button class="mini-btn" onclick="applyImgCropPreset(0)">Free</button>
      <button class="mini-btn" onclick="applyImgCropPreset(16/9)">16:9</button>
      <button class="mini-btn" onclick="applyImgCropPreset(9/16)">9:16</button>
      <button class="mini-btn" onclick="applyImgCropPreset(1)">1:1</button>
      <button class="mini-btn" onclick="applyImgCropPreset(4/3)">4:3</button>
      <button class="mini-btn" onclick="applyImgCropPreset(4/5)">4:5</button>
      <button class="mini-btn" onclick="resetImgCrop()">Reset Crop</button>
      <button class="mini-btn" onclick="cycleImgRotate()" id="imgRotBtn">Rot: 0°</button>
      <button class="mini-btn" onclick="toggleImgFlip('flipH')" id="imgFlipHBtn">Flip H</button>
      <button class="mini-btn" onclick="toggleImgFlip('flipV')" id="imgFlipVBtn">Flip V</button>
    </div>
    <div class="studio-color-row">
      <strong style="font-size:11px;color:var(--primary)">Color &amp; Enhance:</strong>
      <label class="studio-slider-group" title="Brightness matching PIL ImageEnhance.Brightness (double-click to reset)">
        Bright <input type="range" class="studio-slider" id="imgEditBright" min="-0.5" max="0.5" step="0.02" value="0" oninput="applyImgColorPreview()" ondblclick="this.value='0';applyImgColorPreview()"/>
        <span class="studio-val" id="imgEditBrightVal">+0.00</span>
      </label>
      <label class="studio-slider-group" title="Contrast matching PIL ImageEnhance.Contrast (double-click to reset)">
        Contrast <input type="range" class="studio-slider" id="imgEditContrast" min="0.5" max="1.8" step="0.02" value="1" oninput="applyImgColorPreview()" ondblclick="this.value='1';applyImgColorPreview()"/>
        <span class="studio-val" id="imgEditContrastVal">1.00x</span>
      </label>
      <label class="studio-slider-group" title="Saturation matching PIL ImageEnhance.Color (double-click to reset)">
        Sat <input type="range" class="studio-slider" id="imgEditSat" min="0" max="2" step="0.05" value="1" oninput="applyImgColorPreview()" ondblclick="this.value='1';applyImgColorPreview()"/>
        <span class="studio-val" id="imgEditSatVal">1.00x</span>
      </label>
      <label class="studio-slider-group" title="UnsharpMask sharpen applied on render (double-click to reset)">
        Sharpen <input type="range" class="studio-slider" id="imgEditSharpen" min="0" max="1" step="0.1" value="0" style="width:110px" oninput="applyImgColorPreview()" ondblclick="this.value='0';applyImgColorPreview()"/>
        <span class="studio-val" id="imgEditSharpenVal">0.0</span>
      </label>
      <button class="mini-btn" onclick="resetImgColorStudio()">Reset Color</button>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding-top:4px;border-top:1px solid var(--border)">
      <select class="input" id="imgOutFormat" style="padding:4px 8px">
        <option value="orig">Keep Original Format</option>
        <option value="jpg">JPG (Compact)</option>
        <option value="png">PNG (Lossless)</option>
        <option value="webp">WEBP (Modern)</option>
      </select>
      <label style="font-size:11px;color:var(--muted)">Quality <input type="number" id="imgOutQuality" min="50" max="98" value="94" class="input" style="width:52px;padding:3px 6px"/></label>
      <select class="input" id="imgSaveMode" style="padding:4px 8px">
        <option value="copy">Save as Copy (_edited)</option>
        <option value="overwrite">Save Over Original</option>
      </select>
      <label style="font-size:11px;color:var(--muted)"><input type="checkbox" id="imgToEditsFolder"/> Save to Edits\</label>
      <label style="font-size:11px;color:var(--muted)"><input type="checkbox" id="imgRecycle"/> Recycle Old</label>
      <span id="imgOutSizeBadge" style="font-size:11px;color:var(--primary);font-weight:700"></span>
      <span style="flex:1"></span>
      <button class="pill-btn" id="imgStudioQueueBtn" onclick="executeImgStudioEdit(true)">+ Add to Queue</button>
      <button class="pill-btn primary" id="imgExportBtn" onclick="executeImgStudioEdit(false)">Render &amp; Save Pic</button>
    </div>
  </div>
</div>

<!-- Universal Audio / PDF / Text / File Overlay -->
<div class="overlay" id="docOverlay">
  <div class="dialog-hdr" style="background:var(--panel);padding:10px 16px">
    <strong id="docTitle" style="flex:1">File</strong>
    <div style="display:flex;gap:6px">
      <a id="docDl" download><button class="pill-btn">Download</button></a>
      <button class="pill-btn" onclick="openTransferModal([state.activeFile], true, state.activeFileHostId||state.activeHostId)">Move</button>
      <button class="pill-btn danger" onclick="deleteSingleOverlayFile(false)">♻ Recycle</button>
      <button class="pill-btn danger" onclick="deleteSingleOverlayFile(true)">✕ Del Forever</button>
      <button class="pill-btn" onclick="closeDocOverlay()">Close</button>
    </div>
  </div>
  <div id="docBody" style="flex:1;overflow:auto;display:flex;align-items:center;justify-content:center;padding:16px"></div>
</div>

<!-- Render Job Details & Error Modal -->
<div class="dialog-bg" id="jobDetailModal" style="z-index:215" onclick="if(event.target===this)closeDialog('jobDetailModal')">
  <div class="dialog" style="max-width:620px">
    <div class="dialog-hdr">
      <div><strong id="jobDetailTitle">Render Job</strong><div id="jobDetailSub" style="font-size:11px;color:var(--muted)"></div></div>
      <button class="pill-btn" onclick="closeDialog('jobDetailModal')">Close</button>
    </div>
    <div class="dialog-body" id="jobDetailBody" style="display:flex;flex-direction:column;gap:10px"></div>
  </div>
</div>

<!-- Cloud & Storage Apps Modal -->
<div class="dialog-bg" id="cloudModal">
  <div class="dialog">
    <div class="dialog-hdr">
      <div><strong>Cloud & Storage Apps</strong><div style="font-size:11px;color:var(--muted)">Browse Google Drive directly as a separate tab or connect Dropbox, OneDrive, iCloud, MEGA, or any sync/NAS folder</div></div>
      <button class="pill-btn" onclick="closeDialog('cloudModal')">Close</button>
    </div>
    <div class="dialog-body" id="cloudModalBody"></div>
  </div>
</div>

<!-- Built-In Compressor & Upscaler Studio Modal -->
<div class="dialog-bg" id="optimizeModal">
  <div class="dialog">
    <div class="dialog-hdr">
      <div><strong id="optTitle">Media Optimizer</strong><div id="optSub" style="font-size:11px;color:var(--muted)"></div></div>
      <div style="display:flex;gap:6px">
        <button class="chip active" id="optTabCmp" onclick="switchOptTab('compress')">Compressor</button>
        <button class="chip" id="optTabUp" onclick="switchOptTab('upscale')">Upscaler & Enhancer</button>
        <button class="pill-btn" onclick="closeDialog('optimizeModal')">Close</button>
      </div>
    </div>
    <div class="dialog-body" id="optBody"></div>
  </div>
</div>

<!-- Devices & PIN-Only Pairing Modal -->
<div class="dialog-bg" id="devicesModal">
  <div class="dialog">
    <div class="dialog-hdr">
      <div><strong>Devices & Wi-Fi Discovery</strong><div style="font-size:11px;color:var(--muted)">Tap Connect on any PC, Laptop, Fold, Tablet, or iPhone and enter ONLY its 6-digit PIN</div></div>
      <button class="pill-btn" onclick="closeDialog('devicesModal')">Close</button>
    </div>
    <div class="dialog-body" id="devicesBody"></div>
  </div>
</div>

<!-- Move / Copy Cross-Device Modal -->
<div class="dialog-bg" id="transferModal">
  <div class="dialog">
    <div class="dialog-hdr">
      <strong id="transferTitle">Move / Copy Files</strong>
      <button class="pill-btn" onclick="closeDialog('transferModal')">Close</button>
    </div>
    <div class="dialog-body">
      <div class="chip-row" id="transferHostChips"></div>
      <div style="display:flex;gap:8px;align-items:center">
        <button class="mini-btn" onclick="transferUp()">↑ Up</button>
        <span id="transferPathLbl" style="font-size:12px;color:var(--muted);flex:1;overflow:hidden;text-overflow:ellipsis"></span>
        <button class="mini-btn" onclick="createTransferSubfolder()">+ New Folder</button>
      </div>
      <div id="transferFoldersList" style="max-height:240px;overflow-y:auto;display:flex;flex-direction:column;gap:4px"></div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
        <div style="display:flex;gap:6px">
          <button class="chip" id="modeMoveChip" onclick="setTransferMove(true)">Move (Delete Source)</button>
          <button class="chip" id="modeCopyChip" onclick="setTransferMove(false)">Copy (Keep Source)</button>
        </div>
        <button class="pill-btn primary" onclick="executeTransfer()">Transfer Here</button>
      </div>
    </div>
  </div>
</div>

<!-- Smart Auto-Group Organizer Modal -->
<div class="dialog-bg" id="organizeModal">
  <div class="dialog" style="max-width:680px">
    <div class="dialog-hdr">
      <div>
        <strong>✨ Smart Auto-Group Organizer</strong>
        <div id="orgPathLbl" style="font-size:11px;color:var(--muted)"></div>
      </div>
      <button class="pill-btn" onclick="closeDialog('organizeModal')">Close</button>
    </div>
    <div class="dialog-body">
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
        <span style="font-size:12px;color:var(--muted)">Group By:</span>
        <button class="chip active" id="orgStratPrefix" onclick="loadOrganizePreview('prefix')">Creator / Title Prefix</button>
        <button class="chip" id="orgStratDate" onclick="loadOrganizePreview('date')">Month (YYYY-MM)</button>
        <button class="chip" id="orgStratType" onclick="loadOrganizePreview('type')">Media Type</button>
      </div>
      <div id="orgBody" style="max-height:360px;overflow-y:auto;display:flex;flex-direction:column;gap:6px"></div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
        <span id="orgSummary" style="font-size:12px;color:var(--muted)"></span>
        <button class="pill-btn primary" id="orgApplyBtn" onclick="applyOrganizeGroups()">Move Into Folders</button>
      </div>
    </div>
  </div>
</div>

<!-- Per-Device Media Gather & Move-to-Drop-Zone Modal -->
<div class="dialog-bg" id="gatherModal">
  <div class="dialog" id="gatherDialog" style="width:98vw;max-width:98vw;height:95vh;max-height:95vh;border-radius:16px">
    <div class="dialog-hdr">
      <div>
        <strong>🧹 Gather Media to Drop Zone</strong>
        <div id="gatherSubLbl" style="font-size:11px;color:var(--muted)">Scans this device for folders containing Videos or Pics (skips empty/non-media folders)</div>
      </div>
      <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
        <button class="pill-btn primary" id="gatherModeWizardBtn" onclick="setGatherMode('wizard')">Step-by-Step Wizard</button>
        <button class="pill-btn" id="gatherModeChecklistBtn" onclick="setGatherMode('checklist')">Folder Checklist</button>
        <button class="pill-btn" id="gatherModeMergeBtn" onclick="setGatherMode('merge')" title="Match multiple folder names or filenames across all folders, move into a Drop Zone, and delete empty old folders">🔍 Search &amp; Merge</button>
        <button class="pill-btn" id="gatherModeDupesBtn" onclick="setGatherMode('dupes')" title="Find duplicate videos and pics across folders">👯 Duplicate Scanner</button>
        <button class="pill-btn" id="gatherFullViewBtn" onclick="toggleGatherFullView()" title="Toggle Full View vs Compact Dialog">🗗 Compact</button>
        <button class="pill-btn" onclick="closeGatherModal()">Close</button>
      </div>
    </div>
    <div class="dialog-body" id="gatherDialogBody" style="flex:1;min-height:0;overflow:hidden;display:flex;flex-direction:column">
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
        <select class="input" id="gatherScopeSelect" onchange="onGatherScopeChange()" style="padding:5px 9px;font-size:12px">
          <option value="all">Scan Every Folder (Folder-by-Folder Wizard)</option>
          <option value="mediastore_videos" id="gatherScopeMediaStoreVidOpt">All Device Videos (Full Device + MediaStore — Excludes Drop Zones)</option>
          <option value="mediastore" id="gatherScopeMediaStoreOpt">All Device Media (Full Device + MediaStore — Excludes Drop Zones)</option>
          <option value="current">Scan Current Folder Only</option>
        </select>
        <button class="pill-btn" onclick="rescanCurrentGatherMode()">↻ Rescan</button>
        <button class="mini-btn" id="gatherSelAllBtn" onclick="selectAllGather(true)">Select All in Folder</button>
        <button class="mini-btn" id="gatherDeselAllBtn" onclick="selectAllGather(false)">Clear Folder</button>
        <select class="input" id="gatherSortSelect" onchange="setGatherSort(this.value)" style="padding:4px 8px;font-size:12px" title="Sort files inside this folder">
          <option value="size:desc">Sort: Size ↓ (Largest)</option>
          <option value="size:asc">Sort: Size ↑ (Smallest)</option>
          <option value="name:asc">Sort: Name A–Z</option>
          <option value="name:desc">Sort: Name Z–A</option>
          <option value="date:desc">Sort: Newest</option>
          <option value="date:asc">Sort: Oldest</option>
          <option value="duration:desc">Sort: Longest</option>
          <option value="type:vid">Sort: Videos First</option>
          <option value="type:pic">Sort: Pics First</option>
        </select>
        <input class="input" id="gatherFileFilterInput" oninput="setGatherFileFilter(this.value)" placeholder="🔍 Filter filenames..." style="padding:4px 9px;font-size:12px;width:165px"/>
        <div id="gatherCardSizeWrap" style="display:flex;align-items:center;gap:6px;padding:3px 9px;background:var(--card);border:1px solid var(--border);border-radius:999px">
          <span style="font-size:11px;color:var(--muted)">Card Size</span>
          <input type="range" id="gatherCardSizeRange" min="140" max="420" step="10" value="240" oninput="setGatherCardSize(this.value)" style="width:95px;accent-color:var(--primary);cursor:pointer"/>
          <span id="gatherCardSizeLbl" style="font-size:11px;font-weight:700;min-width:36px;text-align:right">240px</span>
        </div>
        <span style="flex:1"></span>
        <span id="gatherCountLbl" style="font-size:12px;color:var(--primary);font-weight:700"></span>
      </div>
      <div id="gatherBody" style="flex:1;min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:8px"></div>
      <div id="gatherDestRow" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding-top:8px;border-top:1px solid var(--border)">
        <span style="font-size:12px;color:var(--muted)">Destination Drop Zone:</span>
        <select class="input" id="gatherDestSelect" onchange="onGatherDestChange()" style="flex:1;min-width:180px;padding:5px 9px"></select>
        <button class="mini-btn" onclick="createDropZoneFromGather()">+ New Drop Zone</button>
      </div>
      <div id="gatherWizardFooter" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between">
        <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
          <button class="pill-btn" id="gatherPrevBtn" onclick="gatherStep(-1)">← Prev Folder</button>
          <button class="pill-btn" id="gatherSkipBtn" onclick="gatherSkipFolder()" title="Clear any selections in this folder and move to the next folder">Skip Folder</button>
          <button class="pill-btn" id="gatherNextBtn" onclick="gatherStep(1)">Next Folder →</button>
        </div>
        <button class="pill-btn primary" id="gatherMoveSelectedBtn" onclick="executeGatherSelectedFiles()">Move Selected Media to Drop Zone</button>
      </div>
      <div id="gatherChecklistFooter" style="display:none;gap:8px;flex-wrap:wrap;align-items:center;justify-content:flex-end">
        <button class="pill-btn" id="gatherMoveFoldersBtn" onclick="executeGatherMove('folders')" title="Move the checked folders themselves into the Drop Zone">Move Checked Folders</button>
        <button class="pill-btn primary" id="gatherMoveFilesBtn" onclick="executeGatherMove('files')" title="Move every video & pic inside the checked folders directly into the Drop Zone so everything is together">Move All Videos &amp; Pics Together</button>
      </div>
      <div id="gatherMergeFooter" style="display:none;gap:10px;flex-wrap:wrap;align-items:center;justify-content:space-between">
        <label style="display:flex;align-items:center;gap:6px;font-size:12px;cursor:pointer">
          <input type="checkbox" id="gatherMergeDeleteOldChk" checked style="accent-color:var(--primary)"/>
          <span>🗑 Delete old source folder(s) once empty after moving</span>
        </label>
        <button class="pill-btn primary" id="gatherMergeExecBtn" onclick="executeGatherMerge()">Merge &amp; Move Matching Folders to Drop Zone</button>
      </div>
      <div id="gatherDupesFooter" style="display:none;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between">
        <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
          <button class="mini-btn" onclick="autoSelectDuplicates('keep_drop_oldest')">Auto-Check Extras (Keep Drop Zone / Oldest)</button>
          <button class="mini-btn" onclick="autoSelectDuplicates('keep_newest')">Auto-Check Extras (Keep Newest)</button>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <button class="pill-btn" id="gatherDupeMoveBtn" onclick="executeDuplicateAction('move')">Move Checked to Drop Zone</button>
          <button class="pill-btn danger" id="gatherDupeTrashBtn" onclick="executeDuplicateAction('delete')">♻ Move Checked Copies to Recycle Bin</button>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- In-Wizard Media Preview Modal (sits above gatherModal without losing state) -->
<div class="dialog-bg" id="gatherPreviewModal" style="z-index:220" onclick="if(event.target===this)closeGatherPreview()">
  <div class="dialog" style="width:min(1040px,96vw);max-width:96vw;max-height:92vh">
    <div class="dialog-hdr">
      <div style="min-width:0;flex:1">
        <strong id="gatherPrevTitle" style="display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Preview</strong>
        <div id="gatherPrevSub" style="font-size:11px;color:var(--muted)"></div>
        <div id="gatherPrevPath" class="selectable" style="font-size:11px;color:var(--primary);font-family:Consolas,monospace;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:2px" title=""></div>
      </div>
      <button class="pill-btn" onclick="closeGatherPreview()">✕ Back to Wizard</button>
    </div>
    <div class="dialog-body" style="gap:10px">
      <div id="gatherPrevStage" style="background:#000;border-radius:12px;display:flex;align-items:center;justify-content:center;min-height:320px;max-height:66vh;overflow:hidden"></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between">
        <div style="display:flex;gap:6px;align-items:center">
          <button class="pill-btn" id="gatherPrevItemBtn" onclick="stepGatherPreview(-1)">← Prev</button>
          <button class="pill-btn" id="gatherNextItemBtn" onclick="stepGatherPreview(1)">Next →</button>
        </div>
        <div style="display:flex;gap:8px;align-items:center">
          <button class="pill-btn" id="gatherPrevVlcBtn" onclick="openGatherPreviewInVlc()" title="Launch in VLC / External Player">▶ Open in VLC</button>
          <button class="pill-btn" id="gatherPrevCheckBtn" onclick="toggleGatherPreviewCheck()">☐ Check for Move</button>
          <button class="pill-btn primary" onclick="closeGatherPreview()">Done</button>
        </div>
      </div>
    </div>
  </div>
</div>
<div class="dialog-bg" id="dvDialogModal" style="z-index:260">
  <div class="dialog" style="max-width:440px">
    <div class="dialog-hdr">
      <strong id="dvDlgTitle">Confirm</strong>
      <button class="mini-btn" id="dvDlgCloseBtn">✕</button>
    </div>
    <div class="dialog-body" style="gap:12px">
      <div id="dvDlgMsg" style="font-size:13px;line-height:1.45;color:var(--text);white-space:pre-line"></div>
      <input class="input" id="dvDlgInput" style="display:none;width:100%"/>
      <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:4px">
        <button class="pill-btn" id="dvDlgCancelBtn">Cancel</button>
        <button class="pill-btn primary" id="dvDlgOkBtn">OK</button>
      </div>
    </div>
  </div>
</div>

<!-- Comprehensive Settings Modal (All Android Settings + PC Controls) -->
<div class="dialog-bg" id="settingsModal">
  <div class="dialog">
    <div class="dialog-hdr"><strong>DeckVault Settings</strong><button class="pill-btn" onclick="closeDialog('settingsModal')">Close</button></div>
    <div class="dialog-body" id="settingsBody"></div>
  </div>
</div>

<!-- Updates & Full GitHub Changelog Modal -->
<div class="dialog-bg" id="updatesModal">
  <div class="dialog" style="max-width:780px">
    <div class="dialog-hdr">
      <strong>DeckVault Updates &amp; Changelog</strong>
      <div style="display:flex;gap:8px;align-items:center">
        <button class="pill-btn" onclick="checkPcUpdate(true, false)">Check GitHub</button>
        <button class="pill-btn" onclick="closeDialog('updatesModal')">Close</button>
      </div>
    </div>
    <div class="dialog-body" id="updatesBody"></div>
  </div>
</div>

<!-- LAN Browser Login Modal -->
<div class="dialog-bg" id="lanLoginModal">
  <div class="dialog" style="max-width:390px">
    <div class="dialog-hdr"><strong>Unlock DeckVault</strong></div>
    <div class="dialog-body">
      <div style="font-size:12px;color:var(--muted)">Enter the 6-digit PIN shown on DeckVault Companion to connect from this browser.</div>
      <input class="input" id="lanPinInput" inputmode="numeric" maxlength="6" placeholder="6-digit PIN"/>
      <button class="pill-btn primary" onclick="pairLanBrowser()">Unlock</button>
      <a href="/DeckVault.apk" style="color:var(--primary);font-size:12px;text-align:center;text-decoration:none">Download Android APK (v1.4.1)</a>
      <div id="lanErr" style="color:var(--danger);font-size:12px"></div>
    </div>
  </div>
</div>

<div class="marquee-rect" id="marqueeRect"></div>
<div class="ctx-menu" id="ctxMenu"></div>
<div class="drop-mask" id="dropMask">Drop files here to upload to current folder</div>
<div class="toast" id="toast"></div>

<script>
const PALETTE_SPECS = {
  cobalt: {
    label: "Electric Cobalt",
    primary: "#60a5fa", onPrimary: "#051c3d", primaryContainer: "#1a438a", onPrimaryContainer: "#dbeafe",
    secondary: "#38bdf8", secondaryContainer: "#123b59", tertiary: "#a5b4fc",
    tonalBg: "#091324", tonalPanel: "#0f1d35", tonalCard: "#142544", tonalElevated: "#1b3157", tonalHighest: "#243f6e", tonalBorder: "#2b4b80",
    textPrimary: "#eff6ff", textSecondary: "#93b7ea",
  },
  emerald: {
    label: "Emerald Forest",
    primary: "#34d399", onPrimary: "#02291a", primaryContainer: "#0a5c41", onPrimaryContainer: "#d1fae5",
    secondary: "#2dd4bf", secondaryContainer: "#0f4c45", tertiary: "#a7f3d0",
    tonalBg: "#071712", tonalPanel: "#0c221a", tonalCard: "#112e24", tonalElevated: "#173c2f", tonalHighest: "#1e4d3c", tonalBorder: "#25614c",
    textPrimary: "#ecfdf5", textSecondary: "#8cd9b5",
  },
  amethyst: {
    label: "Royal Amethyst",
    primary: "#c084fc", onPrimary: "#2b094f", primaryContainer: "#561fa6", onPrimaryContainer: "#f3e8ff",
    secondary: "#f472b6", secondaryContainer: "#661a45", tertiary: "#93c5fd",
    tonalBg: "#120c20", tonalPanel: "#1b132e", tonalCard: "#23183c", tonalElevated: "#2e204e", tonalHighest: "#3b2963", tonalBorder: "#4a347b",
    textPrimary: "#f5f3ff", textSecondary: "#c4b5fd",
  },
  crimson: {
    label: "Crimson Velvet",
    primary: "#fb7185", onPrimary: "#450614", primaryContainer: "#9f1239", onPrimaryContainer: "#ffe4e6",
    secondary: "#fbbf24", secondaryContainer: "#633a08", tertiary: "#fda4af",
    tonalBg: "#1b0a10", tonalPanel: "#280f17", tonalCard: "#33141d", tonalElevated: "#421a26", tonalHighest: "#542231", tonalBorder: "#6a2a3d",
    textPrimary: "#fff1f2", textSecondary: "#f9a8b8",
  },
  amber: {
    label: "Amber Sunburst",
    primary: "#fbbf24", onPrimary: "#362002", primaryContainer: "#8c4808", onPrimaryContainer: "#fef3c7",
    secondary: "#fb923c", secondaryContainer: "#6e2f0a", tertiary: "#fde68a",
    tonalBg: "#191207", tonalPanel: "#241a0b", tonalCard: "#2e220e", tonalElevated: "#3c2c13", tonalHighest: "#4c3818", tonalBorder: "#63481f",
    textPrimary: "#fffbeb", textSecondary: "#f6c768",
  },
  "cyber-teal": {
    label: "Cyber Teal",
    primary: "#2dd4bf", onPrimary: "#022923", primaryContainer: "#0d5e57", onPrimaryContainer: "#ccfbf1",
    secondary: "#f472b6", secondaryContainer: "#661a45", tertiary: "#38bdf8",
    tonalBg: "#071619", tonalPanel: "#0d2024", tonalCard: "#122b30", tonalElevated: "#18393f", tonalHighest: "#204a52", tonalBorder: "#265a64",
    textPrimary: "#f0fdfa", textSecondary: "#7be3d4",
  },
  slate: {
    label: "Matte Slate",
    primary: "#b9c3de", onPrimary: "#1c2233", primaryContainer: "#2b344b", onPrimaryContainer: "#e1e6f5",
    secondary: "#a0bac2", secondaryContainer: "#202e34", tertiary: "#cbb6bf",
    tonalBg: "#0d1017", tonalPanel: "#141822", tonalCard: "#1a1f2c", tonalElevated: "#222838", tonalHighest: "#2b3245", tonalBorder: "#353d54",
    textPrimary: "#edf0f7", textSecondary: "#9ea6ba",
  },
  sage: {
    label: "Matte Sage",
    primary: "#a8c2b2", onPrimary: "#13261b", primaryContainer: "#23382c", onPrimaryContainer: "#d6e6dc",
    secondary: "#acbdc7", secondaryContainer: "#212e35", tertiary: "#c7bea8",
    tonalBg: "#0c120e", tonalPanel: "#131b16", tonalCard: "#19231d", tonalElevated: "#202d25", tonalHighest: "#28382f", tonalBorder: "#31443a",
    textPrimary: "#edf2ee", textSecondary: "#9baea1",
  },
  clay: {
    label: "Matte Clay",
    primary: "#d1b3a7", onPrimary: "#2f1d17", primaryContainer: "#3f2b23", onPrimaryContainer: "#f0ddd6",
    secondary: "#b5bcc7", secondaryContainer: "#252a34", tertiary: "#bebfa7",
    tonalBg: "#130e0d", tonalPanel: "#1b1513", tonalCard: "#231b18", tonalElevated: "#2d231f", tonalHighest: "#382c27", tonalBorder: "#473731",
    textPrimary: "#f3efea", textSecondary: "#b3a29b",
  },
  "plain-black": {
    label: "Plain Black",
    primary: "#e2e2e7", onPrimary: "#141418", primaryContainer: "#282830", onPrimaryContainer: "#f2f2f5",
    secondary: "#b3b3bc", secondaryContainer: "#1f1f26", tertiary: "#c8c8d0",
    tonalBg: "#0e0e12", tonalPanel: "#14151a", tonalCard: "#1a1b21", tonalElevated: "#22232b", tonalHighest: "#2b2c36", tonalBorder: "#2e303a",
    textPrimary: "#ededef", textSecondary: "#a0a1ac",
  },
  synthwave: {
    label: "Synthwave Neon",
    primary: "#ff4fd8", onPrimary: "#3d0230", primaryContainer: "#7c1265", onPrimaryContainer: "#ffd6f5",
    secondary: "#22d3ee", secondaryContainer: "#0c4a5e", tertiary: "#facc15",
    tonalBg: "#12081c", tonalPanel: "#1b0d29", tonalCard: "#231236", tonalElevated: "#2e1846", tonalHighest: "#3b2059", tonalBorder: "#532c7d",
    textPrimary: "#fdf2ff", textSecondary: "#e2a9ec",
  },
  sakura: {
    label: "Sakura Blossom",
    primary: "#f9a8d4", onPrimary: "#420d28", primaryContainer: "#7a234e", onPrimaryContainer: "#fce7f3",
    secondary: "#fda4af", secondaryContainer: "#691d2b", tertiary: "#f5d0fe",
    tonalBg: "#180d14", tonalPanel: "#22131c", tonalCard: "#2b1924", tonalElevated: "#38212f", tonalHighest: "#46293b", tonalBorder: "#5e3850",
    textPrimary: "#fff1f7", textSecondary: "#e5adc6",
  },
  "solar-orange": {
    label: "Solar Flare",
    primary: "#fb923c", onPrimary: "#3b1802", primaryContainer: "#8a3808", onPrimaryContainer: "#ffedd5",
    secondary: "#facc15", secondaryContainer: "#5c4505", tertiary: "#f87171",
    tonalBg: "#190e07", tonalPanel: "#24150b", tonalCard: "#2e1b0f", tonalElevated: "#3d2515", tonalHighest: "#4d2f1b", tonalBorder: "#694126",
    textPrimary: "#fff7ed", textSecondary: "#f0b48a",
  },
  "toxic-lime": {
    label: "Acid Lime",
    primary: "#a3e635", onPrimary: "#1d2e04", primaryContainer: "#3d620b", onPrimaryContainer: "#ecfccb",
    secondary: "#34d399", secondaryContainer: "#0d5239", tertiary: "#bef264",
    tonalBg: "#0b1407", tonalPanel: "#111e0b", tonalCard: "#17290f", tonalElevated: "#1f3715", tonalHighest: "#28461b", tonalBorder: "#365f24",
    textPrimary: "#f7fee7", textSecondary: "#b5db84",
  },
  glacier: {
    label: "Glacier Ice",
    primary: "#38bdf8", onPrimary: "#03263a", primaryContainer: "#0c4e75", onPrimaryContainer: "#e0f2fe",
    secondary: "#67e8f9", secondaryContainer: "#104c59", tertiary: "#bae6fd",
    tonalBg: "#07131a", tonalPanel: "#0c1d27", tonalCard: "#112734", tonalElevated: "#183445", tonalHighest: "#1f4257", tonalBorder: "#295873",
    textPrimary: "#f0f9ff", textSecondary: "#8dcbe8",
  },
  ultraviolet: {
    label: "Ultraviolet",
    primary: "#818cf8", onPrimary: "#14184f", primaryContainer: "#343b9c", onPrimaryContainer: "#e0e7ff",
    secondary: "#c084fc", secondaryContainer: "#52218a", tertiary: "#60a5fa",
    tonalBg: "#0c0d1f", tonalPanel: "#13152e", tonalCard: "#191c3d", tonalElevated: "#222652", tonalHighest: "#2b3066", tonalBorder: "#3b428a",
    textPrimary: "#eef2ff", textSecondary: "#a8b0ef",
  },
  "ruby-fire": {
    label: "Ruby Ember",
    primary: "#f43f5e", onPrimary: "#450512", primaryContainer: "#94112c", onPrimaryContainer: "#ffe4e6",
    secondary: "#fb923c", secondaryContainer: "#6b2b08", tertiary: "#fda4af",
    tonalBg: "#1a080d", tonalPanel: "#260d14", tonalCard: "#32111b", tonalElevated: "#411724", tonalHighest: "#521d2d", tonalBorder: "#6e283e",
    textPrimary: "#fff1f2", textSecondary: "#f099a8",
  },
  "gold-luxe": {
    label: "Champagne Gold",
    primary: "#eab308", onPrimary: "#332502", primaryContainer: "#785706", onPrimaryContainer: "#fef9c3",
    secondary: "#fde047", secondaryContainer: "#594b07", tertiary: "#f59e0b",
    tonalBg: "#141108", tonalPanel: "#1d190c", tonalCard: "#262110", tonalElevated: "#332c16", tonalHighest: "#42391d", tonalBorder: "#594d27",
    textPrimary: "#fefce8", textSecondary: "#d9c678",
  },
  "ayu-mirage": {
    label: "Ayu Mirage",
    primary: "#ffcc66", onPrimary: "#332404", primaryContainer: "#694e14", onPrimaryContainer: "#fff3d6",
    secondary: "#73d0ff", secondaryContainer: "#154663", tertiary: "#d4bfff",
    tonalBg: "#1f2430", tonalPanel: "#242936", tonalCard: "#2a303f", tonalElevated: "#32394b", tonalHighest: "#3b4358", tonalBorder: "#465068",
    textPrimary: "#cbccc6", textSecondary: "#8a919e",
  },
  "ayu-dark": {
    label: "Ayu Dark",
    primary: "#ffb454", onPrimary: "#331e02", primaryContainer: "#69420e", onPrimaryContainer: "#ffebd1",
    secondary: "#59c2ff", secondaryContainer: "#103f5e", tertiary: "#d2a6ff",
    tonalBg: "#0b0e14", tonalPanel: "#0f131a", tonalCard: "#141922", tonalElevated: "#1b212d", tonalHighest: "#232b3a", tonalBorder: "#2d374a",
    textPrimary: "#bfbdb6", textSecondary: "#7d8594",
  },
  catppuccin: {
    label: "Catppuccin",
    primary: "#cba6f7", onPrimary: "#2b1647", primaryContainer: "#53357a", onPrimaryContainer: "#f2e8ff",
    secondary: "#f5c2e7", secondaryContainer: "#663459", tertiary: "#89b4fa",
    tonalBg: "#1e1e2e", tonalPanel: "#242437", tonalCard: "#2b2b40", tonalElevated: "#34344d", tonalHighest: "#3e3e5c", tonalBorder: "#4c4c6e",
    textPrimary: "#cdd6f4", textSecondary: "#a6adc8",
  },
  "tokyo-night": {
    label: "Tokyo Night",
    primary: "#7aa2f7", onPrimary: "#0c1b42", primaryContainer: "#24407d", onPrimaryContainer: "#dbeafe",
    secondary: "#bb9af7", secondaryContainer: "#462f78", tertiary: "#7dcfff",
    tonalBg: "#16161e", tonalPanel: "#1a1b26", tonalCard: "#212331", tonalElevated: "#292c3e", tonalHighest: "#33374d", tonalBorder: "#414868",
    textPrimary: "#c0caf5", textSecondary: "#8994c2",
  },
  nord: {
    label: "Nord Frost",
    primary: "#88c0d0", onPrimary: "#0d262e", primaryContainer: "#264e5c", onPrimaryContainer: "#dff4fa",
    secondary: "#81a1c1", secondaryContainer: "#293d54", tertiary: "#b48ead",
    tonalBg: "#242933", tonalPanel: "#2a303c", tonalCard: "#313846", tonalElevated: "#3b4252", tonalHighest: "#434c5e", tonalBorder: "#4c566a",
    textPrimary: "#eceff4", textSecondary: "#aeb8cc",
  },
  dracula: {
    label: "Dracula",
    primary: "#bd93f9", onPrimary: "#240e47", primaryContainer: "#4c2c7d", onPrimaryContainer: "#f1e8ff",
    secondary: "#ff79c6", secondaryContainer: "#6e224f", tertiary: "#8be9fd",
    tonalBg: "#1e1f29", tonalPanel: "#242633", tonalCard: "#2b2d3c", tonalElevated: "#343749", tonalHighest: "#3f4359", tonalBorder: "#4e536e",
    textPrimary: "#f8f8f2", textSecondary: "#a4adc9",
  },
  gruvbox: {
    label: "Gruvbox Warm",
    primary: "#fabd2f", onPrimary: "#332202", primaryContainer: "#6b4b08", onPrimaryContainer: "#fef3c7",
    secondary: "#fe8019", secondaryContainer: "#692c06", tertiary: "#b8bb26",
    tonalBg: "#1d2021", tonalPanel: "#242424", tonalCard: "#2c2b29", tonalElevated: "#363330", tonalHighest: "#423e3a", tonalBorder: "#544e48",
    textPrimary: "#ebdbb2", textSecondary: "#bdae93",
  },
  "monochrome-ice": {
    label: "Silver Ice",
    primary: "#f4f4f5", onPrimary: "#141416", primaryContainer: "#323238", onPrimaryContainer: "#ffffff",
    secondary: "#a1a1aa", secondaryContainer: "#27272c", tertiary: "#d4d4d8",
    tonalBg: "#0a0a0c", tonalPanel: "#121215", tonalCard: "#19191e", tonalElevated: "#222229", tonalHighest: "#2c2c35", tonalBorder: "#393944",
    textPrimary: "#fafafa", textSecondary: "#a1a1aa",
  },
};

const SURFACE_STYLES = {
  lumen_studio: { label: "Lumen Studio", subtitle: "Default · Pure #000000 OLED · pill controls · Geist · ribbons spotlight" },
  lumen_creator: { label: "Lumen Creator", subtitle: "Pure #000000 OLED · crisp 10px controls · Geist · violet contours" },
  tonal: { label: "Classic: Tonal Dark", subtitle: "Rich Material 3 color-tinted surfaces" },
  hybrid: { label: "Classic: OLED + Tonal", subtitle: "Pure #000000 backdrop with tinted Material cards" },
  neon: { label: "Classic: OLED Neon", subtitle: "Pure #000000 backdrop with vivid glowing accents" },
  glass: { label: "Classic: Frosted Glass", subtitle: "Translucent blurred panels over a tinted aurora backdrop" },
  midnight: { label: "Classic: Midnight Aurora", subtitle: "Deep ambient gradient backdrop with crisp matte cards" },
  light: { label: "Classic: Daylight Clean", subtitle: "Crisp light Material 3 surfaces tinted with your palette" },
};

function hexToRgb(hex){
  const clean = String(hex || "#000000").replace("#", "");
  const full = clean.length === 3 ? clean.split("").map(c => c + c).join("") : clean.padEnd(6, "0").slice(0, 6);
  const n = parseInt(full, 16) || 0;
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
function rgbToHex(r, g, b){
  const clamp = (v) => Math.max(0, Math.min(255, Math.round(v)));
  return "#" + [clamp(r), clamp(g), clamp(b)].map(x => x.toString(16).padStart(2, "0")).join("");
}
function rgbToHsl(r, g, b){
  r /= 255; g /= 255; b /= 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  let h = 0, s = 0, l = (max + min) / 2;
  if(max !== min){
    const d = max - min;
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    if(max === r) h = (g - b) / d + (g < b ? 6 : 0);
    else if(max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h /= 6;
  }
  return [h * 360, s * 100, l * 100];
}
function hslToRgb(h, s, l){
  h = ((h % 360) + 360) % 360 / 360;
  s = Math.max(0, Math.min(100, s)) / 100;
  l = Math.max(0, Math.min(100, l)) / 100;
  if(s === 0){ const v = l * 255; return [v, v, v]; }
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const hue2rgb = (t) => {
    if(t < 0) t += 1; if(t > 1) t -= 1;
    if(t < 1/6) return p + (q - p) * 6 * t;
    if(t < 1/2) return q;
    if(t < 2/3) return p + (q - p) * (2/3 - t) * 6;
    return p;
  };
  return [hue2rgb(h + 1/3) * 255, hue2rgb(h) * 255, hue2rgb(h - 1/3) * 255];
}
function shiftHexHsl(hex, hueDelta = 0, satMult = 1, lightDelta = 0){
  const [r, g, b] = hexToRgb(hex);
  const [h, s, l] = rgbToHsl(r, g, b);
  const [nr, ng, nb] = hslToRgb(h + hueDelta, s * satMult, l + lightDelta);
  return rgbToHex(nr, ng, nb);
}
function isHexLight(hex){
  const [r, g, b] = hexToRgb(hex);
  return (0.299 * r + 0.587 * g + 0.114 * b) > 152;
}
function buildCustomSpec(accentHex, secondaryHex, bgBaseHex){
  const p = /^#[0-9a-fA-F]{6}$/.test(accentHex || "") ? accentHex : "#60a5fa";
  const sec = /^#[0-9a-fA-F]{6}$/.test(secondaryHex || "") ? secondaryHex : shiftHexHsl(p, 35, 1, 0);
  const bg = /^#[0-9a-fA-F]{6}$/.test(bgBaseHex || "") ? bgBaseHex : lerpHex("#0b0d14", p, 0.08);
  return {
    label: "Custom",
    primary: p,
    onPrimary: isHexLight(p) ? "#0a0e17" : "#f8fafc",
    primaryContainer: lerpHex(bg, p, 0.30),
    onPrimaryContainer: lerpHex(p, "#ffffff", 0.72),
    secondary: sec,
    secondaryContainer: lerpHex(bg, sec, 0.26),
    tertiary: shiftHexHsl(p, -35, 0.95, 6),
    tonalBg: bg,
    tonalPanel: lerpHex(bg, "#ffffff", 0.04),
    tonalCard: lerpHex(bg, "#ffffff", 0.08),
    tonalElevated: lerpHex(bg, "#ffffff", 0.13),
    tonalHighest: lerpHex(bg, "#ffffff", 0.18),
    tonalBorder: lerpHex(lerpHex(bg, "#ffffff", 0.16), p, 0.18),
    textPrimary: "#f1f5f9",
    textSecondary: lerpHex("#94a3b8", p, 0.16),
  };
}

function lerpHex(hexA, hexB, t){
  const [r1, g1, b1] = hexToRgb(hexA);
  const [r2, g2, b2] = hexToRgb(hexB);
  return rgbToHex(r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t);
}

function normalizePaletteKey(raw){
  const legacyMap = { "":"cobalt", "pal-sage":"sage", "pal-sand":"amber", "pal-rose":"crimson", "pal-stone":"slate" };
  if(raw in legacyMap) return legacyMap[raw];
  return PALETTE_SPECS[raw] ? raw : "cobalt";
}

function isLumenStyle(sKey){ return sKey === "lumen_studio" || sKey === "lumen_creator"; }

function mountLumenIcons(root=document){
  if(!window.LumenIcons) return;
  const preset = prefs?.surfaceStyle === "lumen_creator" ? "creator" : "studio";
  root.querySelectorAll("[data-lu-ico]").forEach(el => {
    const nm = el.getAttribute("data-lu-ico");
    const sz = Number(el.getAttribute("data-lu-size") || 18);
    try { el.innerHTML = window.LumenIcons.svg(nm, preset, sz); el.style.display = "inline-flex"; } catch {}
  });
}

function toggleLumenRail(){
  prefs.lumenRailCollapsed = !prefs.lumenRailCollapsed;
  savePrefs();
  applyVisualPrefs();
}

function setLumenStyle(next){
  prefs.surfaceStyle = next;
  prefs.pureBlack = (next !== "tonal" && next !== "light");
  if(next === "lumen_studio"){ prefs.uiFont = "geist"; prefs.viewMode = "gallery"; }
  else if(next === "lumen_creator"){ prefs.uiFont = "geist"; prefs.viewMode = "list"; }
  savePrefs();
  if(!isLumenStyle(next)){ state.treeCollapsed = false; }
  else { state.treeCollapsed = true; }
  applyVisualPrefs();
  applyResponsiveLayout();
  renderBrowser();
  if(document.getElementById("allDrivesOverlay")?.classList.contains("open")) refreshAllDrives();
}

function syncFromLumenSearch(val){
  const sb = document.getElementById("searchBox");
  if(sb && sb.value !== val) sb.value = val;
  onSearchInput();
}

function toggleLumenToolsMenu(ev){
  if(ev) ev.stopPropagation();
  const pop = document.getElementById("lumenToolsPopover");
  const btn = document.getElementById("lumenToolsBtn");
  if(!pop || !btn) return;
  const open = !pop.classList.contains("open");
  pop.classList.toggle("open", open);
  if(open){
    const r = btn.getBoundingClientRect();
    pop.style.top = Math.min(window.innerHeight - 420, r.bottom + 6) + "px";
    pop.style.left = Math.max(12, Math.min(window.innerWidth - 268, r.right - 250)) + "px";
    const g = document.getElementById("luToolGlobal");
    if(g){ g.textContent = state.globalSearch ? "On" : "Off"; g.classList.toggle("active", !!state.globalSearch); }
    const rc = document.getElementById("luToolRec");
    if(rc){ rc.textContent = state.recursive ? "On" : "Off"; rc.classList.toggle("active", !!state.recursive); }
    const ed = document.getElementById("luToolEdits");
    const edOn = isEditsFolderEnabled(state.currentPath);
    if(ed){ ed.textContent = edOn ? "On" : "Off"; ed.classList.toggle("active", edOn); }
  }
}
function closeLumenToolsMenu(){ document.getElementById("lumenToolsPopover")?.classList.remove("open"); }
document.addEventListener("click", (ev)=>{
  const pop = document.getElementById("lumenToolsPopover");
  if(pop?.classList.contains("open") && !pop.contains(ev.target) && !ev.target.closest("#lumenToolsBtn")) pop.classList.remove("open");
});

function cycleQuickStyle(){
  const cur = prefs.surfaceStyle || "lumen_studio";
  const next = cur === "lumen_studio" ? "lumen_creator" : cur === "lumen_creator" ? "hybrid" : "lumen_studio";
  setLumenStyle(next);
  showToast("Theme style: " + (SURFACE_STYLES[next]?.label || next));
}

function applyMaterialTheme(paletteKey, surfaceKey){
  const pKey = normalizePaletteKey(paletteKey);
  const sKey = SURFACE_STYLES[surfaceKey] ? surfaceKey : "lumen_studio";
  const isLumen = isLumenStyle(sKey);
  const isMonoPal = !prefs?.useCustomColors && (pKey === "plain-black" || pKey === "monochrome-ice");
  const isLumenAccented = isLumen && !isMonoPal;
  const baseSpec = prefs?.useCustomColors
    ? buildCustomSpec(prefs.customAccent, prefs.customSecondary, prefs.customBg)
    : PALETTE_SPECS[pKey];
  const hueD = Number(prefs?.hueShift || 0);
  const satM = Math.max(0.5, Math.min(1.5, Number(prefs?.satBoost ?? 100) / 100));
  const shadeD = Number(prefs?.shadeShift || 0);
  const txAccent = (h) => (hueD === 0 && satM === 1) ? h : shiftHexHsl(h, hueD, satM, 0);
  const txSurf = (h) => (hueD === 0 && satM === 1 && shadeD === 0) ? h : shiftHexHsl(h, hueD, satM, shadeD * 0.45);
  const spec = {
    ...baseSpec,
    primary: txAccent(baseSpec.primary),
    secondary: txAccent(baseSpec.secondary),
    tertiary: txAccent(baseSpec.tertiary),
    primaryContainer: txSurf(baseSpec.primaryContainer),
    secondaryContainer: txSurf(baseSpec.secondaryContainer),
    tonalBg: txSurf(baseSpec.tonalBg),
    tonalPanel: txSurf(baseSpec.tonalPanel),
    tonalCard: txSurf(baseSpec.tonalCard),
    tonalElevated: txSurf(baseSpec.tonalElevated),
    tonalHighest: txSurf(baseSpec.tonalHighest),
    tonalBorder: txSurf(baseSpec.tonalBorder),
  };
  let bg, panel, card, elev, high, border, borderStrong, textMain, muted, primary, onPrimary, primCont, onPrimCont, secCont, success, warn, danger;
  let ambientBg = "none";
  borderStrong = spec.tonalBorder;
  textMain = spec.textPrimary;
  onPrimary = isHexLight(spec.primary) ? "#0a0e17" : "#f8fafc";
  primCont = spec.primaryContainer;
  onPrimCont = spec.onPrimaryContainer;
  secCont = spec.secondaryContainer;
  if(sKey === "lumen_studio"){
    bg = "#000000"; panel = "#0a0b0e"; card = "#101116"; elev = "#141418"; high = "#262830";
    border = isLumenAccented ? lerpHex("#23242c", spec.primary, 0.22) : "#23242c";
    borderStrong = isLumenAccented ? lerpHex("#3f3f48", spec.primary, 0.42) : "#3f3f48";
    textMain = "#ffffff"; muted = "#92949f";
    primary = isLumenAccented ? spec.primary : "#ffffff";
    onPrimary = isLumenAccented ? (isHexLight(spec.primary) ? "#000000" : "#ffffff") : "#000000";
    primCont = isLumenAccented ? spec.primaryContainer : "#262830";
    onPrimCont = isLumenAccented ? spec.onPrimaryContainer : "#ffffff";
    secCont = isLumenAccented ? spec.secondaryContainer : "#17171c";
    success = "#77d6af"; warn = "#ffb267"; danger = "#ff858c";
  }else if(sKey === "lumen_creator"){
    bg = "#000000"; panel = "#070709"; card = "#0e0e11"; elev = "#17171c"; high = "#25252d";
    border = isLumenAccented ? lerpHex("#222228", spec.primary, 0.22) : "#222228";
    borderStrong = isLumenAccented ? lerpHex("#393941", spec.primary, 0.42) : "#393941";
    textMain = "#fafafd"; muted = "#a2a2ad";
    primary = isLumenAccented ? spec.primary : "#fafafd";
    onPrimary = isLumenAccented ? (isHexLight(spec.primary) ? "#080809" : "#ffffff") : "#080809";
    primCont = isLumenAccented ? spec.primaryContainer : "#25252d";
    onPrimCont = isLumenAccented ? spec.onPrimaryContainer : "#fafafd";
    secCont = isLumenAccented ? spec.secondaryContainer : "#16161b";
    success = "#77d6af"; warn = "#ffb267"; danger = "#ff858c";
  }else if(sKey === "tonal"){
    bg = spec.tonalBg; panel = spec.tonalPanel; card = spec.tonalCard; elev = spec.tonalElevated;
    high = spec.tonalHighest; border = spec.tonalBorder; muted = spec.textSecondary; primary = spec.primary;
    success = "#7ad6a2"; warn = "#f0c674"; danger = "#f28b96";
  }else if(sKey === "neon"){
    bg = "#000000";
    panel = lerpHex("#000000", spec.tonalPanel, 0.45);
    card = lerpHex("#000000", spec.tonalCard, 0.62);
    elev = lerpHex("#000000", spec.tonalElevated, 0.72);
    high = lerpHex("#000000", spec.tonalHighest, 0.80);
    border = lerpHex(spec.tonalBorder, spec.primary, 0.56);
    muted = lerpHex(spec.textSecondary, spec.primary, 0.14);
    primary = (pKey === "plain-black" && !prefs?.useCustomColors) ? spec.primary : lerpHex(spec.primary, "#ffffff", 0.10);
    success = "#5ee89a"; warn = "#fbbf24"; danger = "#fb7185";
  }else if(sKey === "glass"){
    bg = lerpHex("#04060b", spec.tonalBg, 0.75);
    panel = spec.tonalPanel; card = spec.tonalCard; elev = spec.tonalElevated; high = spec.tonalHighest;
    border = lerpHex(spec.tonalBorder, spec.primary, 0.34);
    muted = spec.textSecondary; primary = spec.primary;
    success = "#7ad6a2"; warn = "#f0c674"; danger = "#f28b96";
    ambientBg = `radial-gradient(circle at 14% 16%, color-mix(in srgb, ${primary} 22%, transparent), transparent 44%), radial-gradient(circle at 86% 82%, color-mix(in srgb, ${spec.secondary} 18%, transparent), transparent 48%)`;
  }else if(sKey === "midnight"){
    bg = lerpHex("#030408", spec.tonalBg, 0.60);
    panel = lerpHex("#060810", spec.tonalPanel, 0.78);
    card = spec.tonalCard; elev = spec.tonalElevated; high = spec.tonalHighest;
    border = lerpHex(spec.tonalBorder, spec.primary, 0.30);
    muted = spec.textSecondary; primary = spec.primary;
    success = "#7ad6a2"; warn = "#f0c674"; danger = "#f28b96";
    ambientBg = `radial-gradient(ellipse at 18% 0%, color-mix(in srgb, ${primary} 19%, transparent), transparent 52%), radial-gradient(ellipse at 90% 100%, color-mix(in srgb, ${spec.secondary} 15%, transparent), transparent 50%)`;
  }else if(sKey === "light"){
    primary = shiftHexHsl(spec.primary, 0, 1.05, isHexLight(spec.primary) ? -22 : -8);
    onPrimary = "#ffffff";
    bg = lerpHex("#f5f7fb", primary, 0.05);
    panel = lerpHex("#ffffff", primary, 0.03);
    card = "#ffffff";
    elev = lerpHex("#eef2f7", primary, 0.06);
    high = lerpHex("#dfe5ef", primary, 0.10);
    border = lerpHex("#d0d7e3", primary, 0.18);
    textMain = "#111827";
    muted = "#4b5563";
    primCont = lerpHex("#ffffff", primary, 0.16);
    onPrimCont = "#0f172a";
    secCont = lerpHex("#ffffff", spec.secondary, 0.14);
    success = "#16a34a"; warn = "#d97706"; danger = "#dc2626";
  }else{
    bg = "#000000";
    panel = lerpHex("#000000", spec.tonalPanel, 0.72);
    card = spec.tonalCard; elev = spec.tonalElevated; high = spec.tonalHighest;
    border = lerpHex(spec.tonalBorder, spec.primary, 0.24);
    muted = spec.textSecondary; primary = spec.primary;
    success = "#7ad6a2"; warn = "#f0c674"; danger = "#f28b96";
  }
  if(prefs?.ambientMesh && ambientBg === "none" && sKey !== "light"){
    ambientBg = `radial-gradient(circle at 12% 14%, color-mix(in srgb, ${primary} 15%, transparent), transparent 46%), radial-gradient(circle at 88% 88%, color-mix(in srgb, ${spec.secondary} 12%, transparent), transparent 48%)`;
  }
  const fontMap = {
    geist: '"Geist","Segoe UI Variable","Segoe UI",Inter,-apple-system,sans-serif',
    system: '"Segoe UI Variable","Segoe UI",Inter,-apple-system,sans-serif',
    sans: 'Inter,"Segoe UI",Roboto,Helvetica,Arial,sans-serif',
    rounded: '"SF Pro Rounded","Nunito","Segoe UI Variable",Quicksand,sans-serif',
    mono: '"Geist Mono","Cascadia Code","JetBrains Mono",Consolas,monospace',
  };
  const glowNorm = Math.max(0, Math.min(1, Number(prefs?.glowIntensity ?? (sKey === "neon" ? 80 : 25)) / 100));
  const rs = document.documentElement.style;
  rs.setProperty("--bg", bg);
  rs.setProperty("--panel", panel);
  rs.setProperty("--card", card);
  rs.setProperty("--elev", elev);
  rs.setProperty("--high", high);
  rs.setProperty("--border", border);
  rs.setProperty("--border-strong", borderStrong);
  rs.setProperty("--text", textMain);
  rs.setProperty("--muted", muted);
  rs.setProperty("--primary", primary);
  rs.setProperty("--on-primary", onPrimary);
  rs.setProperty("--primary-container", primCont);
  rs.setProperty("--on-primary-container", onPrimCont);
  rs.setProperty("--secondary", isLumenAccented ? spec.secondary : (isLumen ? (sKey === "lumen_creator" ? "#d2d2da" : "#bbbcc7") : spec.secondary));
  rs.setProperty("--secondary-container", secCont);
  rs.setProperty("--tertiary", isLumenAccented ? spec.tertiary : (isLumen ? "#b7ccff" : spec.tertiary));
  rs.setProperty("--success", success);
  rs.setProperty("--warn", warn);
  rs.setProperty("--danger", danger);
  rs.setProperty("--ui-radius", (isLumen ? 14 : Math.max(4, Math.min(22, Number(prefs?.uiRadius ?? 15)))) + "px");
  rs.setProperty("--glow-strength", String(glowNorm));
  rs.setProperty("--ui-font", fontMap[isLumen ? (prefs?.uiFont || "geist") : (prefs?.uiFont || "system")] || fontMap.geist);
  rs.setProperty("--ambient-bg", ambientBg);
  document.body.classList.toggle("is-lumen", isLumen);
  document.body.classList.toggle("lu-rail-mini", isLumen && !!prefs?.lumenRailCollapsed);
  document.body.classList.toggle("lu-overview-collapsed", isLumen && !!prefs?.lumenHeroCollapsed);
  document.body.classList.toggle("lumen-accented", isLumenAccented);
  const _lrt = document.getElementById("luRailToggleBtn");
  if(_lrt){
    const mini = !!prefs?.lumenRailCollapsed;
    _lrt.title = mini ? "Expand sidebar" : "Collapse sidebar to icons";
    _lrt.setAttribute("aria-label", _lrt.title);
  }
  document.body.classList.toggle("surf-lumen-studio", sKey === "lumen_studio");
  document.body.classList.toggle("surf-lumen-creator", sKey === "lumen_creator");
  document.body.classList.toggle("surf-neon", sKey === "neon");
  document.body.classList.toggle("surf-glass", sKey === "glass");
  document.body.classList.toggle("surf-midnight", sKey === "midnight");
  document.body.classList.toggle("surf-light", sKey === "light");
  document.body.classList.toggle("soft", sKey === "tonal" || sKey === "light");
  document.body.classList.toggle("has-glow", glowNorm > 0.02);
  const styleBtn = document.getElementById("titleStyleBtn");
  if(styleBtn){
    styleBtn.textContent = sKey === "lumen_studio" ? "Lumen Studio" : sKey === "lumen_creator" ? "Lumen Creator" : "Classic";
  }
  document.getElementById("luSegStudio")?.classList.toggle("active", sKey === "lumen_studio");
  document.getElementById("luSegCreator")?.classList.toggle("active", sKey === "lumen_creator");
  document.getElementById("luSegClassic")?.classList.toggle("active", !isLumen);
  mountLumenIcons(document);
}

const DEFAULT_PREFS = {
  pureBlack: true,
  surfaceStyle: "lumen_studio",
  palette: "cobalt",
  useCustomColors: false,
  customAccent: "#60a5fa",
  customSecondary: "#c084fc",
  customBg: "#091324",
  hueShift: 0,
  satBoost: 100,
  shadeShift: 0,
  uiRadius: 14,
  glowIntensity: 0,
  uiFont: "geist",
  ambientMesh: false,
  ambientEffect: "none",
  ambientDensity: 70,
  ambientSpeed: 100,
  ambientOpacity: 65,
  ambientTint: false,
  ambientPauseOnVideo: false,
  viewMode: localStorage.getItem("dv_view") || "gallery",
  sort: localStorage.getItem("dv_sort") || "size:desc",
  gridCols: 0, // 0 = auto responsive
  cardMinPx: 195,
  cardAspect: "16/10",
  compactList: false,
  showRail: true,
  showInspector: true,
  showDriveStrips: true,
  showQuickFolders: true,
  showTreeCounts: true,
  showSizes: true,
  showDuration: true,
  showResolution: true,
  showFilenames: true,
  showDates: true,
  hoverStoryboard: true,
  clickScrubJump: true,
  autoPlayVideos: true,
  defaultSpeed: 1.0,
  seekStep: 10,
  defaultTrimMode: "lossless",
  defaultCrf: 22,
  recycleDefault: false,
  autoCheckUpdates: true,
  showTreeFiles: true,
  folderWidthPx: 300,
  inspectorWidthPx: 280,
};

let prefs = (() => {
  try {
    const saved = JSON.parse(localStorage.getItem("dv_prefs") || "{}");
    const merged = Object.assign({}, DEFAULT_PREFS, saved);
    if (localStorage.getItem("dv_pure_black") === "0" && saved.pureBlack === undefined && saved.surfaceStyle === undefined) {
      merged.pureBlack = false;
      merged.surfaceStyle = "tonal";
    }
    if (!saved.surfaceStyle) {
      merged.surfaceStyle = merged.pureBlack ? "hybrid" : "tonal";
    }
    merged.palette = normalizePaletteKey(saved.palette ?? localStorage.getItem("dv_pal") ?? "cobalt");
    if (!saved._recycleDefaultOffV172) {
      merged.recycleDefault = false;
      merged._recycleDefaultOffV172 = true;
      localStorage.setItem("dv_prefs", JSON.stringify(merged));
    }
    if (!saved._ambientPlayerBarsV173) {
      merged.ambientPauseOnVideo = false;
      merged._ambientPlayerBarsV173 = true;
      localStorage.setItem("dv_prefs", JSON.stringify(merged));
    }
    if (!saved._lumenDefaultV180) {
      merged.surfaceStyle = "lumen_studio";
      merged.pureBlack = true;
      merged.uiFont = "geist";
      merged._lumenDefaultV180 = true;
      localStorage.setItem("dv_prefs", JSON.stringify(merged));
    }
    if (!saved._lumenLayoutV181) {
      merged.surfaceStyle = "lumen_studio";
      merged.pureBlack = true;
      merged.uiFont = "geist";
      merged.showInspector = false;
      merged.lumenHeroCollapsed = false;
      merged._lumenLayoutV181 = true;
      localStorage.setItem("dv_prefs", JSON.stringify(merged));
    }
    return merged;
  } catch { return Object.assign({}, DEFAULT_PREFS); }
})();

function savePrefs(){ localStorage.setItem("dv_prefs", JSON.stringify(prefs)); }
function setPref(key, val){ prefs[key]=val; savePrefs(); applyVisualPrefs(); renderBrowser(); }

const state = {
  token: localStorage.getItem("dv_web_token") || "",
  localHostId: "",
  localDeviceName: "This PC",
  localPin: "",
  localIps: [],
  treeCollapsed: isLumenStyle(prefs.surfaceStyle),
  hosts: [],
  activeHostId: "",
  activeHostOs: "",
  iosPhotosStatus: "",
  iosPhotosAuthorized: null,
  drives: [],
  quickFolders: [],
  currentPath: "",
  parentPath: "",
  treeSort: (["size", "date", "name"].includes(localStorage.getItem("dv_tree_sort")) ? localStorage.getItem("dv_tree_sort") : "size"),
  treeChildren: [],
  filter: "all",
  recursive: localStorage.getItem("dv_recursive") !== "0",
  spaceHogs: false,
  galleryMode: false,
  spaceSaved: 0,
  folders: [],
  files: [],
  browserRenderLimit: 180,
  selected: new Set(),
  selectMode: false,
  lastSelectedIdx: -1,
  focusedFile: null,
  discovered: [],
  activeFile: null,
  activeFileHostId: "",
  _submittingJob: false,
  transferItems: [],
  transferMove: true,
  transferHostId: "",
  transferPath: "",
  transferParent: "",
  edit: { cropActive:false, cropPreview:false, x:0, y:0, w:1, h:1, rotate:0, flipH:false, flipV:false, muteOut:false, segments:[{start:0,end:0}], activeSegIdx:0 },
  abLoop: false,
  isTranscode: false,
  transcodeOffsetSec: 0,
  vidDurationSec: 0,
  favorites: [],
  gdrive: null,
  cloudProviders: [],
  opt: { items:[], hostId:"", tab:"compress", est:null },
  split: { open:false, hostId:"", currentPath:"", parentPath:"", drives:[], quickFolders:[], folders:[], files:[], selected:new Set(), lastSelectedIdx:-1, viewMode:"gallery", sort:"size:desc", filter:"all", query:"", widthPx:540 },
  jobs: [],
  queueCollapsed: false,
  busyTasks: new Map(),
  busySeq: 0,
  activeStudioJobId: "",
  activeOptJobIds: [],
  _lastDoneIds: new Set(),
  _lastErrIds: new Set(),
  audioCtx: null,
  gainNode: null,
  sbMetaMap: {},
};

function escHtml(s){ return String(s??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
function fmtDateTime(ms){
  if(!ms) return "";
  try{ return new Date(ms).toLocaleString([], {month:"numeric", day:"numeric", year:"2-digit", hour:"numeric", minute:"2-digit"}); }
  catch{ return new Date(ms).toLocaleString(); }
}
function beginBusy(label="Loading...", pct=null){
  const id = ++state.busySeq;
  state.busyTasks.set(id, {label, pct});
  refreshGlobalProgressUI();
  return id;
}
function setBusyProgress(id, pct, label){
  const t = state.busyTasks.get(id);
  if(!t) return;
  if(pct !== undefined) t.pct = pct;
  if(label) t.label = label;
  refreshGlobalProgressUI();
}
function endBusy(id){
  state.busyTasks.delete(id);
  refreshGlobalProgressUI();
}
function refreshGlobalProgressUI(){
  const bar = document.getElementById("globalLoadBar");
  const fill = document.getElementById("globalLoadFill");
  const pill = document.getElementById("titleStatusPill");
  const activeJobs = (state.jobs||[]).filter(j=>j.status==="running"||j.status==="queued");
  const runningJob = (state.jobs||[]).find(j=>j.status==="running");
  if(state.busyTasks.size > 0){
    const tasks = Array.from(state.busyTasks.values());
    const last = tasks[tasks.length - 1];
    bar.classList.add("active");
    if(typeof last.pct === "number"){
      bar.classList.remove("indeterminate");
      fill.style.width = Math.max(3, Math.min(100, last.pct)) + "%";
      if(pill) pill.textContent = `${last.label} (${Math.round(last.pct)}%)`;
    }else{
      bar.classList.add("indeterminate");
      fill.style.width = "";
      if(pill) pill.textContent = last.label;
    }
    return;
  }
  if(runningJob){
    const p = Math.max(2, Math.min(100, Number(runningJob.progressPct||0)));
    bar.classList.add("active");
    bar.classList.remove("indeterminate");
    fill.style.width = p + "%";
    if(pill) pill.textContent = `${runningJob.title} • ${Math.round(p)}%`;
    return;
  }
  bar.classList.remove("active","indeterminate");
  fill.style.width = "0%";
  if(pill){
    const curHost = state.hosts.find(h=>h.hostId===state.activeHostId);
    const queuedN = activeJobs.length;
    pill.textContent = queuedN>0 ? `${queuedN} queued` : (curHost ? `${curHost.label||curHost.name} • Connected` : "Connected");
  }
}

function fmt(b){if(b==null||b<0)return"";const u=["B","KB","MB","GB","TB"];let i=0,v=b;while(v>=1024&&i<u.length-1){v/=1024;i++}return(i===0?Math.round(v):(v>=10?v.toFixed(1):v.toFixed(2)))+" "+u[i]}
function fmtDur(ms){if(!ms||ms<=0)return"";const s=Math.floor(ms/1000),h=Math.floor(s/3600),m=Math.floor((s%3600)/60),sc=s%60;return h>0?`${h}:${String(m).padStart(2,'0')}:${String(sc).padStart(2,'0')}`:`${m}:${String(sc).padStart(2,'0')}`}
function fmtPrec(sec){if(!isFinite(sec)||sec<0)sec=0;const t=Math.round(sec*10)/10,h=Math.floor(t/3600),m=Math.floor((t%3600)/60),r=(t%60).toFixed(1).padStart(4,'0');return h>0?`${h}:${String(m).padStart(2,'0')}:${r}`:`${m}:${r}`}
function fmtRes(w,h){if(!w||!h)return"";const m=Math.min(w,h),x=Math.max(w,h);if(x>=3800||m>=2100)return"4K";if(x>=2500||m>=1400)return"1440p";if(x>=1900||m>=1050)return"1080p";if(x>=1250||m>=700)return"720p";return m+"p"}
function devBadge(os="",name=""){const o=(os||"").toLowerCase(),n=(name||"").toLowerCase();if(o.includes("ios")||n.includes("iphone"))return"iOS";if(o.includes("android")&&(n.includes("tab")||n.includes("pad")))return"TAB";if(o.includes("android"))return"PHN";if(n.includes("laptop")||n.includes("book"))return"LAP";return"PC"}
function showToast(m, ms=2800){const t=document.getElementById("toast");t.textContent=m;t.classList.add("open");clearTimeout(window._tt);window._tt=setTimeout(()=>t.classList.remove("open"),ms)}

/* Frameless Window Bridge */
function initDesktopChrome(){
  const isPyWebView = !!(window.pywebview);
  document.getElementById("winCtrls").classList.toggle("show", isPyWebView);
  document.getElementById("winEdges").style.display = isPyWebView ? "block" : "none";
  document.getElementById("dragRegion").ondblclick = () => { if(window.pywebview) winAction("toggle_max"); };
  if(isPyWebView){
    document.querySelectorAll(".win-edge").forEach(el=>{
      el.onmousedown = async (e) => {
        e.preventDefault();
        const edge = el.dataset.edge;
        const b = await window.pywebview.api.get_bounds();
        const sx = e.screenX, sy = e.screenY;
        const move = (ev) => {
          const dx = ev.screenX - sx, dy = ev.screenY - sy;
          let x=b.x, y=b.y, w=b.w, h=b.h;
          if(edge.includes("e")) w = b.w + dx;
          if(edge.includes("s")) h = b.h + dy;
          if(edge.includes("w")){ w = Math.max(760, b.w - dx); x = b.x + (b.w - w); }
          if(edge.includes("n")){ h = Math.max(520, b.h - dy); y = b.y + (b.h - h); }
          window.pywebview.api.set_bounds(x, y, w, h);
        };
        const up = () => { window.removeEventListener("mousemove", move); window.removeEventListener("mouseup", up); };
        window.addEventListener("mousemove", move);
        window.addEventListener("mouseup", up);
      };
    });
  }
}
window.addEventListener("pywebviewready", initDesktopChrome);
function winAction(fn){ if(window.pywebview?.api?.[fn]) window.pywebview.api[fn](); }

/* AyuGram-Style Ambient Weather & Particle Engine */
const AmbientEngine = (() => {
  let rafId = 0;
  let lastTs = 0;
  let particles = [];
  let activeEffect = "none";
  let resizeBound = false;
  let shootingStar = null;
  let matrixCols = [];

  function getCanvas(){ return document.getElementById("ambientCanvas"); }
  function resize(){
    const c = getCanvas(); if(!c) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    c.width = Math.max(1, Math.floor(window.innerWidth * dpr));
    c.height = Math.max(1, Math.floor(window.innerHeight * dpr));
    const ctx = c.getContext("2d");
    if(ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function makeParticle(effect, w, h, randomY){
    const y = randomY ? Math.random() * h : (effect === "embers" ? h + 12 : -14);
    if(effect === "snow"){
      return { x: Math.random() * w, y, r: 1.2 + Math.random() * 2.8, vy: 22 + Math.random() * 38, vx: -8 + Math.random() * 16, phase: Math.random() * 6.28, amp: 10 + Math.random() * 18, a: 0.35 + Math.random() * 0.55 };
    }
    if(effect === "rain"){
      return { x: Math.random() * (w + 120) - 60, y, len: 12 + Math.random() * 18, vy: 420 + Math.random() * 260, vx: -55 - Math.random() * 35, lw: 0.8 + Math.random() * 0.9, a: 0.22 + Math.random() * 0.42 };
    }
    if(effect === "sakura"){
      return { x: Math.random() * w, y, r: 3.5 + Math.random() * 4.5, vy: 28 + Math.random() * 32, vx: 14 + Math.random() * 26, rot: Math.random() * 6.28, vrot: (Math.random() - 0.5) * 2.2, phase: Math.random() * 6.28, a: 0.45 + Math.random() * 0.4 };
    }
    if(effect === "embers"){
      return { x: Math.random() * w, y, r: 1.1 + Math.random() * 2.4, vy: -(32 + Math.random() * 52), vx: (Math.random() - 0.5) * 24, phase: Math.random() * 6.28, life: 0.4 + Math.random() * 0.6 };
    }
    if(effect === "fireflies"){
      return { x: Math.random() * w, y: Math.random() * h, r: 1.8 + Math.random() * 2.8, vx: (Math.random() - 0.5) * 22, vy: (Math.random() - 0.5) * 18, phase: Math.random() * 6.28, pulse: 1.1 + Math.random() * 1.6 };
    }
    if(effect === "stars"){
      return { x: Math.random() * w, y: Math.random() * h, r: 0.6 + Math.random() * 1.6, phase: Math.random() * 6.28, pulse: 0.8 + Math.random() * 2.2, a: 0.25 + Math.random() * 0.75 };
    }
    return { x: Math.random() * w, y };
  }
  function targetCount(effect){
    const d = Math.max(15, Math.min(180, Number(prefs?.ambientDensity ?? 70))) / 100;
    const base = effect === "rain" ? 115 : effect === "stars" ? 130 : effect === "sakura" ? 42 : effect === "fireflies" ? 36 : 80;
    return Math.max(10, Math.round(base * d));
  }
  function seed(effect){
    const w = window.innerWidth || 1280, h = window.innerHeight || 720;
    const cnt = targetCount(effect);
    particles = [];
    for(let i = 0; i < cnt; i++) particles.push(makeParticle(effect, w, h, true));
    if(effect === "matrix"){
      const cols = Math.max(16, Math.floor(w / 22));
      matrixCols = Array.from({ length: cols }, () => Math.random() * h);
    }
    shootingStar = null;
  }
  function accentRgb(){
    const raw = getComputedStyle(document.documentElement).getPropertyValue("--primary").trim() || "#60a5fa";
    const [r, g, b] = hexToRgb(raw.startsWith("#") ? raw : "#60a5fa");
    return `${r},${g},${b}`;
  }
  function step(ts){
    rafId = requestAnimationFrame(step);
    if(document.hidden) { lastTs = ts; return; }
    const c = getCanvas(); if(!c) return;
    const ctx = c.getContext("2d"); if(!ctx) return;
    const dt = Math.min(0.05, Math.max(0.001, (ts - (lastTs || ts)) / 1000));
    lastTs = ts;
    const w = window.innerWidth || 1280, h = window.innerHeight || 720;
    ctx.clearRect(0, 0, w, h);

    const vidOv = document.getElementById("videoOverlay");
    const vidOpen = !!vidOv?.classList.contains("open");
    const imgOv = document.getElementById("imageOverlay");
    const imgOpen = !!imgOv?.classList.contains("open");
    const hasOpenModal = !!document.querySelector(".dialog-bg.open");
    let clippedChrome = false;

    if((vidOpen || imgOpen) && !hasOpenModal){
      if(prefs?.ambientPauseOnVideo) return;
      const chromeEls = [];
      if(vidOpen){
        const isFs = vidOv.classList.contains("fullscreen-all");
        const isIdle = isFs && vidOv.classList.contains("hud-idle") && !vidOv.classList.contains("studio-open");
        if(!isFs){
          const tb = document.querySelector(".titlebar");
          if(tb) chromeEls.push(tb);
        }
        if(!isIdle){
          const ht = document.getElementById("vidHudTop");
          const hb = document.getElementById("vidHudBottom");
          if(ht) chromeEls.push(ht);
          if(hb) chromeEls.push(hb);
        }
        const sd = document.getElementById("studioDrawer");
        if(sd && sd.classList.contains("open")) chromeEls.push(sd);
      }else if(imgOpen){
        const tb = document.querySelector(".titlebar");
        if(tb) chromeEls.push(tb);
        const iht = imgOv.querySelector(".hud-top");
        const ihb = imgOv.querySelector(".hud-bottom");
        const isd = document.getElementById("imgStudioDrawer");
        if(iht) chromeEls.push(iht);
        if(ihb) chromeEls.push(ihb);
        if(isd && isd.classList.contains("open")) chromeEls.push(isd);
      }
      const rects = [];
      for(const el of chromeEls){
        const r = el.getBoundingClientRect();
        if(r.width > 1 && r.height > 1) rects.push(r);
      }
      if(!rects.length) return;
      ctx.save();
      ctx.beginPath();
      for(const r of rects) ctx.rect(r.left, r.top, r.width, r.height);
      ctx.clip();
      clippedChrome = true;
    }

    const spd = Math.max(0.25, Math.min(2.5, Number(prefs?.ambientSpeed ?? 100) / 100));
    const op = Math.max(0.08, Math.min(1, Number(prefs?.ambientOpacity ?? 65) / 100));
    const tint = !!prefs?.ambientTint;
    const acc = accentRgb();
    const lightMode = document.body.classList.contains("surf-light");

    const want = targetCount(activeEffect);
    while(particles.length < want) particles.push(makeParticle(activeEffect, w, h, true));
    if(particles.length > want) particles.length = want;

    const tSec = ts / 1000;

    if(activeEffect === "snow"){
      const rgb = tint ? acc : (lightMode ? "71,85,105" : "240,246,255");
      for(const p of particles){
        p.y += p.vy * spd * dt;
        p.x += (p.vx + Math.sin(tSec * 1.1 + p.phase) * p.amp) * spd * dt;
        if(p.y > h + 10){ p.y = -10; p.x = Math.random() * w; }
        if(p.x > w + 15) p.x = -15; else if(p.x < -15) p.x = w + 15;
        ctx.fillStyle = `rgba(${rgb},${(p.a * op).toFixed(3)})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
      }
    }else if(activeEffect === "rain"){
      const rgb = tint ? acc : (lightMode ? "59,130,246" : "170,210,255");
      ctx.lineCap = "round";
      for(const p of particles){
        p.y += p.vy * spd * dt;
        p.x += p.vx * spd * dt;
        if(p.y > h + 24){ p.y = -24; p.x = Math.random() * (w + 120) - 40; }
        ctx.strokeStyle = `rgba(${rgb},${(p.a * op).toFixed(3)})`;
        ctx.lineWidth = p.lw;
        ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.x - p.vx * 0.032, p.y - p.len); ctx.stroke();
      }
    }else if(activeEffect === "sakura"){
      const rgb = tint ? acc : "249,168,212";
      for(const p of particles){
        p.y += p.vy * spd * dt;
        p.x += (p.vx + Math.sin(tSec * 1.3 + p.phase) * 20) * spd * dt;
        p.rot += p.vrot * spd * dt;
        if(p.y > h + 16){ p.y = -14; p.x = Math.random() * w; }
        if(p.x > w + 20) p.x = -20;
        ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
        ctx.fillStyle = `rgba(${rgb},${(p.a * op).toFixed(3)})`;
        ctx.beginPath(); ctx.ellipse(0, 0, p.r, p.r * 0.56, 0, 0, 6.283); ctx.fill();
        ctx.restore();
      }
    }else if(activeEffect === "embers"){
      for(const p of particles){
        p.y += p.vy * spd * dt;
        p.x += (p.vx + Math.sin(tSec * 2.2 + p.phase) * 16) * spd * dt;
        if(p.y < -16){ p.y = h + 12; p.x = Math.random() * w; }
        const fade = Math.max(0.1, Math.min(1, p.y / (h * 0.85)));
        const rgb = tint ? acc : (p.r > 2.2 ? "251,146,60" : "250,204,21");
        ctx.fillStyle = `rgba(${rgb},${(fade * 0.85 * op).toFixed(3)})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
      }
    }else if(activeEffect === "fireflies"){
      const rgb = tint ? acc : "190,242,100";
      for(const p of particles){
        p.x += (p.vx + Math.sin(tSec * 0.7 + p.phase) * 10) * spd * dt;
        p.y += (p.vy + Math.cos(tSec * 0.6 + p.phase) * 10) * spd * dt;
        if(p.x < -20) p.x = w + 20; if(p.x > w + 20) p.x = -20;
        if(p.y < -20) p.y = h + 20; if(p.y > h + 20) p.y = -20;
        const glow = 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(tSec * p.pulse + p.phase));
        const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4.2);
        grad.addColorStop(0, `rgba(${rgb},${(glow * op).toFixed(3)})`);
        grad.addColorStop(1, `rgba(${rgb},0)`);
        ctx.fillStyle = grad;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 4.2, 0, 6.283); ctx.fill();
      }
    }else if(activeEffect === "stars"){
      const rgb = tint ? acc : (lightMode ? "71,85,105" : "235,244,255");
      for(const p of particles){
        const tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(tSec * p.pulse + p.phase));
        ctx.fillStyle = `rgba(${rgb},${(p.a * tw * op).toFixed(3)})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
      }
      if(!shootingStar && Math.random() < 0.006 * spd){
        shootingStar = { x: Math.random() * w * 0.8, y: Math.random() * h * 0.4, vx: 620, vy: 280, life: 1 };
      }
      if(shootingStar){
        shootingStar.x += shootingStar.vx * spd * dt;
        shootingStar.y += shootingStar.vy * spd * dt;
        shootingStar.life -= dt * 1.8;
        if(shootingStar.life <= 0) shootingStar = null;
        else {
          ctx.strokeStyle = `rgba(${rgb},${(shootingStar.life * op).toFixed(3)})`;
          ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.moveTo(shootingStar.x, shootingStar.y); ctx.lineTo(shootingStar.x - 42, shootingStar.y - 19); ctx.stroke();
        }
      }
    }else if(activeEffect === "matrix"){
      const chars = "01DECKVAULTアイウエオカキクケコ";
      const rgb = acc;
      ctx.font = "13px Consolas, monospace";
      for(let i = 0; i < matrixCols.length; i++){
        const x = i * 22 + 6;
        const y = matrixCols[i];
        const ch = chars[Math.floor((y + i * 7) / 14) % chars.length];
        ctx.fillStyle = `rgba(${rgb},${(0.7 * op).toFixed(3)})`;
        ctx.fillText(ch, x, y);
        ctx.fillStyle = `rgba(${rgb},${(0.28 * op).toFixed(3)})`;
        ctx.fillText(chars[(i + 3) % chars.length], x, y - 16);
        matrixCols[i] += (95 + (i % 5) * 24) * spd * dt;
        if(matrixCols[i] > h + 24) matrixCols[i] = -Math.random() * 140;
      }
    }
    if(clippedChrome) ctx.restore();
  }
  function sync(){
    const eff = prefs?.ambientEffect || "none";
    document.body.classList.toggle("ambient-on", eff !== "none");
    if(eff === "none"){
      activeEffect = "none";
      if(rafId){ cancelAnimationFrame(rafId); rafId = 0; }
      const c = getCanvas();
      if(c){ const ctx = c.getContext("2d"); if(ctx) ctx.clearRect(0, 0, c.width, c.height); }
      return;
    }
    if(!resizeBound){ resizeBound = true; window.addEventListener("resize", resize); }
    resize();
    if(eff !== activeEffect){ activeEffect = eff; seed(eff); }
    if(!rafId){ lastTs = performance.now(); rafId = requestAnimationFrame(step); }
  }
  return { sync };
})();

/* Apply Theme, Grid Size & Panel Adjustments */
function applyVisualPrefs(){
  applyMaterialTheme(prefs.palette, prefs.surfaceStyle);
  AmbientEngine.sync();
  document.getElementById("sideRail").classList.toggle("hidden", !prefs.showRail);
  const insp = document.getElementById("inspPane");
  insp.classList.toggle("hidden", !prefs.showInspector);
  document.getElementById("rightResizer").classList.toggle("hidden", !prefs.showInspector);
  document.getElementById("treePane").style.width = prefs.folderWidthPx + "px";
  insp.style.width = prefs.inspectorWidthPx + "px";
  document.documentElement.style.setProperty("--grid-cols", prefs.gridCols > 0 ? prefs.gridCols : 4);
  document.documentElement.style.setProperty("--card-min", prefs.cardMinPx + "px");
  document.documentElement.style.setProperty("--card-aspect", prefs.cardAspect === "auto" ? "16/10" : prefs.cardAspect);
  const _vb = document.getElementById("viewBtn"); if(_vb) _vb.textContent = prefs.viewMode === "gallery" ? "Grid" : "List";
  document.getElementById("sortSelect").value = prefs.sort;
  syncRecursiveChip();
  document.getElementById("seekBackBtn").textContent = "-" + prefs.seekStep + "s";
  document.getElementById("seekFwdBtn").textContent = "+" + prefs.seekStep + "s";

  // Sync grid popover inputs if present
  document.getElementById("popColsRange").value = prefs.gridCols;
  document.getElementById("popColsLbl").textContent = prefs.gridCols === 0 ? "Auto" : prefs.gridCols + " / row";
  document.getElementById("popWidthRange").value = prefs.cardMinPx;
  document.getElementById("popWidthLbl").textContent = prefs.cardMinPx + " px";
  document.getElementById("popMinWrap").style.display = prefs.gridCols === 0 ? "block" : "none";
  document.getElementById("popCompactChk").checked = prefs.compactList;
  document.getElementById("popHoverSbChk").checked = prefs.hoverStoryboard;
  const popJump = document.getElementById("popClickScrubJumpChk");
  if(popJump) popJump.checked = prefs.clickScrubJump !== false;
  document.getElementById("popAspectChips").innerHTML = "";
  const ac = document.getElementById("popAspectChips");
  ac.innerHTML = "";
  [["16/10","16:10"],["16/9","16:9"],["4/3","4:3"],["1/1","1:1"],["auto","Auto"]].forEach(([v,l])=>{
    const b=document.createElement("button");
    b.className="mini-btn"+(prefs.cardAspect===v?" active":"");
    if(prefs.cardAspect===v){b.style.borderColor="var(--primary)";b.style.color="var(--primary)";}
    b.textContent=l; b.onclick=()=>setPref("cardAspect",v); ac.appendChild(b);
  });
  applyResponsiveLayout();
}

function applyResponsiveLayout(){
  const w = window.innerWidth || 1400;
  const insp = document.getElementById("inspPane");
  const rRes = document.getElementById("rightResizer");
  const tree = document.getElementById("treePane");
  const lRes = document.getElementById("leftResizer");
  if(insp){
    if(w <= 1240){
      const open = !!state._narrowInspOpen;
      insp.classList.toggle("drawer-open", open);
      insp.classList.toggle("hidden", !open);
      if(rRes) rRes.classList.add("hidden");
    }else{
      state._narrowInspOpen = false;
      insp.classList.remove("drawer-open");
      insp.classList.toggle("hidden", !prefs.showInspector);
      if(rRes) rRes.classList.toggle("hidden", !prefs.showInspector);
      insp.style.width = prefs.inspectorWidthPx + "px";
    }
  }
  if(tree){
    if(w <= 920){
      const open = !!state._narrowTreeOpen;
      tree.classList.toggle("drawer-open", open);
      tree.classList.toggle("collapsed", !open);
      if(lRes) lRes.classList.add("hidden");
    }else{
      state._narrowTreeOpen = false;
      tree.classList.remove("drawer-open");
      tree.classList.toggle("collapsed", !!state.treeCollapsed);
      if(lRes) lRes.classList.toggle("hidden", !!state.treeCollapsed);
      tree.style.width = (w <= 1240 ? Math.min(prefs.folderWidthPx, 270) : prefs.folderWidthPx) + "px";
    }
  }
}
window.addEventListener("resize", applyResponsiveLayout);

async function sysFetch(url, opts={}){
  const silent = !!opts.silent;
  const bid = silent ? 0 : beginBusy(opts.busyLabel || "Working...");
  try{
    const h=Object.assign({}, opts.headers||{});
    if(state.token) h["X-DeckVault-Token"]=state.token;
    const r=await fetch(url, Object.assign({}, opts, {headers:h}));
    if(r.status===401){document.getElementById("lanLoginModal").classList.add("open");throw new Error("PIN required")}
    if(!r.ok) throw new Error(await r.text());
    return await r.json();
  }finally{
    if(bid) endBusy(bid);
  }
}

/* Live Queue Dock & Job Progress Sync */
let _jobPollTimer = null;
function applyJobsSnapshot(snap){
  const list = snap?.jobs || [];
  const prevIdsKnown = state._jobsInitDone;
  state._jobsInitDone = true;
  state.jobs = list;
  let needFolderRefresh = false;
  const newlyDoneJobs = [];
  list.forEach(j=>{
    if(j.status==="done" && !state._lastDoneIds.has(j.id)){
      state._lastDoneIds.add(j.id);
      if(prevIdsKnown){
        showToast("Completed: " + (j.outputName || j.sourceName || j.title));
        needFolderRefresh = true;
        newlyDoneJobs.push(j);
      }
    }else if(j.status==="error" && !state._lastErrIds.has(j.id)){
      state._lastErrIds.add(j.id);
      if(prevIdsKnown) showToast("Job failed: " + (j.error || j.title));
    }
  });
  renderQueueDock();
  refreshGlobalProgressUI();
  updateInlineJobBoxes();
  const hasActive = list.some(j=>j.status==="running"||j.status==="queued");
  if(hasActive && !_jobPollTimer){
    _jobPollTimer = setInterval(()=>{ refreshJobs(true); }, 550);
  }else if(!hasActive && _jobPollTimer){
    clearInterval(_jobPollTimer);
    _jobPollTimer = null;
  }
  if(needFolderRefresh){
    handleCompletedJobsUpdate(newlyDoneJobs);
  }
}
async function handleCompletedJobsUpdate(newlyDoneJobs){
  if(state.currentPath) await loadFolder(state.currentPath, {silent:true});
  if(state.split.open && state.split.currentPath) loadSplitFolder(state.split.currentPath, {silent:true});
  const latest = [...(newlyDoneJobs||[])].reverse().find(j=>j && j.outputPath);
  if(!latest) return;
  const hid = latest.hostId || state.localHostId;
  let item = null;
  if(hid === state.activeHostId){
    item = (state.files||[]).find(f=>f.path===latest.outputPath || f.name===latest.outputName) || null;
  }
  if(!item) item = await resolveQueuedFileItem(latest);
  if(!item) return;
  if(hid === state.activeHostId) setFocusedFile(item);
  const vidOv = document.getElementById("videoOverlay");
  if(vidOv && vidOv.classList.contains("open")){
    const studioOpen = document.getElementById("studioDrawer")?.classList.contains("open");
    if(item.mediaType !== "video") closeVideoOverlay();
    openFileViewer(item, !!studioOpen, hid);
  }
}
async function refreshJobs(silent=true){
  if(!state.token) return;
  try{
    const snap = await sysFetch("/api/jobs", {silent});
    applyJobsSnapshot(snap);
  }catch{}
}
async function enqueueJobs(type, payloads, openInspector=true){
  if(!Array.isArray(payloads)) payloads = [payloads];
  if(openInspector && !prefs.showInspector) setPref("showInspector", true);
  if(state.queueCollapsed) toggleQueueDock(false);
  const res = await sysFetch("/api/jobs/enqueue", {
    method:"POST",
    headers:{"Content-Type":"application/json"},
    busyLabel:"Adding to Queue...",
    body:JSON.stringify(payloads.length>1 ? {type, batch:payloads} : {type, payload:payloads[0]})
  });
  if(res.snapshot) applyJobsSnapshot(res.snapshot);
  return res;
}
async function cancelJob(id){
  document.querySelectorAll(`button[data-cancel-job="${id}"]`).forEach(b=>{ b.disabled=true; b.textContent="Cancelling..."; });
  try{
    const res = await sysFetch("/api/jobs/cancel", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({id})});
    if(res.snapshot) applyJobsSnapshot(res.snapshot);
    showToast("Cancelling task...");
    setTimeout(()=>refreshJobs(true), 250);
    setTimeout(()=>refreshJobs(true), 750);
  }catch(e){showToast("Cancel failed: "+e.message)}
}
async function clearDoneJobs(){
  try{
    const res = await sysFetch("/api/jobs/clear", {method:"POST", headers:{"Content-Type":"application/json"}, body:"{}"});
    if(res.snapshot) applyJobsSnapshot(res.snapshot);
  }catch{}
}
function toggleQueueDock(forceCollapsed){
  state.queueCollapsed = (forceCollapsed !== undefined) ? !!forceCollapsed : !state.queueCollapsed;
  const dock = document.getElementById("queueDock");
  if(dock) dock.classList.toggle("collapsed", state.queueCollapsed);
  const arr = document.getElementById("queueFoldArrow");
  if(arr) arr.textContent = state.queueCollapsed ? "▸" : "▾";
}
function openQueueInspector(){
  if(!prefs.showInspector) setPref("showInspector", true);
  toggleQueueDock(false);
}
function updateInlineJobBoxes(){
  const sBox = document.getElementById("studioProgressBox");
  if(sBox && state.activeStudioJobId){
    const j = state.jobs.find(x=>x.id===state.activeStudioJobId);
    if(j){
      const p = Math.round(Number(j.progressPct||0));
      document.getElementById("studioProgLabel").textContent = j.status==="done" ? "Done!" : (j.status==="error" ? "Failed" : (j.status==="cancelled" ? "Cancelled" : (j.message||"Rendering...")));
      document.getElementById("studioProgFill").style.width = p + "%";
      document.getElementById("studioProgPct").textContent = p + "%";
      const btn = document.getElementById("exportEditBtn"), qBtn = document.getElementById("studioQueueBtn");
      if(j.status==="done"){
        state.activeStudioJobId = "";
        if(btn){ btn.disabled=false; btn.textContent="Render & Save Edit"; }
        if(qBtn){ qBtn.disabled=false; qBtn.textContent="+ Add to Queue"; }
        setTimeout(()=>{ if(sBox) sBox.style.display="none"; }, 1800);
      }else if(j.status==="error"||j.status==="cancelled"){
        state.activeStudioJobId = "";
        if(btn){ btn.disabled=false; btn.textContent="Render & Save Edit"; }
        if(qBtn){ qBtn.disabled=false; qBtn.textContent="+ Add to Queue"; }
      }
    }
  }
  const oBox = document.getElementById("optLiveProgress");
  if(oBox && state.activeOptJobIds?.length){
    const tracked = state.activeOptJobIds.map(id=>state.jobs.find(j=>j.id===id)).filter(Boolean);
    if(tracked.length){
      const avg = Math.round(tracked.reduce((a,j)=>a+Number(j.progressPct||0),0)/tracked.length);
      const running = tracked.find(j=>j.status==="running") || tracked[0];
      const allDone = tracked.every(j=>j.status==="done");
      const anyErr = tracked.find(j=>j.status==="error");
      document.getElementById("optProgFill").style.width = avg + "%";
      document.getElementById("optProgPct").textContent = avg + "%";
      document.getElementById("optProgLabel").textContent = allDone
        ? `Done (${tracked.length} completed)`
        : (anyErr ? `Error: ${anyErr.error}` : (running.message || running.title));
      const cBtn = document.getElementById("cmpRunBtn"), uBtn = document.getElementById("upRunBtn");
      const cqBtn = document.getElementById("cmpQueueBtn"), uqBtn = document.getElementById("upQueueBtn");
      if(allDone || tracked.every(j=>["done","error","cancelled"].includes(j.status))){
        if(cBtn){ cBtn.disabled=false; cBtn.textContent=`Run Now (${state.opt.items.length})`; }
        if(uBtn){ uBtn.disabled=false; uBtn.textContent=`Upscale Now (${state.opt.items.length})`; }
        if(cqBtn){ cqBtn.disabled=false; cqBtn.textContent="+ Add to Queue"; }
        if(uqBtn){ uqBtn.disabled=false; uqBtn.textContent="+ Add to Queue"; }
        if(allDone){
          const firstOut = tracked[0];
          const actEl = document.getElementById("optProgActions");
          if(actEl && firstOut?.outputPath){
            actEl.innerHTML = `
              <button class="mini-btn" style="border-color:var(--primary);color:var(--primary)" onclick="closeDialog('optimizeModal');openQueuedOutput('${firstOut.id}',false)">▶ Play / Open</button>
              ${firstOut.outputMediaType==="video"?`<button class="mini-btn" onclick="closeDialog('optimizeModal');openQueuedOutput('${firstOut.id}',true)">✂ Edit Studio</button>`:""}
              <button class="mini-btn" onclick="closeDialog('optimizeModal');goToQueuedOutputFolder('${firstOut.id}')">📂 Go to Folder</button>
            `;
          }
          state.activeOptJobIds = [];
        }else{
          state.activeOptJobIds = [];
        }
      }
    }
  }
}
function cancelActiveStudioJob(){ if(state.activeStudioJobId) cancelJob(state.activeStudioJobId); }
function renderQueueDock(){
  const list = state.jobs || [];
  const active = list.filter(j=>j.status==="running"||j.status==="queued");
  const running = list.find(j=>j.status==="running");
  const titleEl = document.getElementById("queueDockTitle");
  const pctEl = document.getElementById("queueDockPct");
  const badgeEl = document.getElementById("inspQueueBadge");
  const footerChip = document.getElementById("footerJobChip");
  const box = document.getElementById("queueList");
  if(titleEl) titleEl.textContent = `Render Queue (${list.length})`;
  if(pctEl) pctEl.textContent = running ? `${Math.round(running.progressPct||0)}%` : (active.length ? `${active.length} queued` : "");
  if(badgeEl){
    badgeEl.style.display = active.length ? "inline-flex" : "none";
    badgeEl.textContent = active.length ? `${active.length} Running` : "";
  }
  if(footerChip){
    if(running){
      footerChip.style.display = "inline";
      footerChip.textContent = `⚙ ${running.title} (${Math.round(running.progressPct||0)}%)`;
    }else if(list.some(j=>j.status==="done")){
      const dCount = list.filter(j=>j.status==="done").length;
      footerChip.style.display = "inline";
      footerChip.textContent = `✓ Queue: ${dCount} done (Click Info)`;
    }else{
      footerChip.style.display = "none";
    }
  }
  if(!box) return;
  if(!list.length){
    box.innerHTML = `<div style="font-size:11px;color:var(--muted);padding:4px">No queued tasks yet. Edits, compressions, upscales, and merges automatically appear here.</div>`;
    return;
  }
  box.innerHTML = "";
  list.forEach(j=>{
    const card = document.createElement("div");
    card.className = "job-card " + (j.status||"");
    card.style.cursor = "pointer";
    card.title = "Click to inspect full job details & restart";
    card.onclick = (ev) => {
      if(ev.target && ev.target.closest("button")) return;
      openJobDetailModal(j.id);
    };
    const pct = Math.max(0, Math.min(100, Number(j.progressPct||0)));
    const isActive = j.status==="running" || j.status==="queued";
    const isErr = j.status==="error";
    const isDone = j.status==="done" && j.outputPath;
    const isMedia = j.outputMediaType==="video" || j.outputMediaType==="image";
    const sizeNote = (isDone && j.newSizeBytes>0) ? `<span>${fmt(j.newSizeBytes)}${j.savedBytes>0?` • Saved ${fmt(j.savedBytes)}`:""}</span>` : "";
    card.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:6px">
        <strong style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1" title="${escHtml(j.title)}">${escHtml(j.title)}</strong>
        <span class="job-badge">${escHtml(j.status==="running"?(Math.round(pct)+"%"):j.status)}</span>
      </div>
      <div class="job-prog-track"><div class="job-prog-fill" style="width:${j.status==="done"?100:pct}%"></div></div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;color:var(--muted);font-size:10px">
        <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1">${escHtml(j.status==="error"?(j.error||"Failed"):(j.message||""))}</span>
        ${sizeNote}
      </div>
      <div style="display:flex;gap:4px;flex-wrap:wrap;margin-top:1px">
        ${isActive?`<button class="mini-btn" data-cancel-job="${j.id}" style="color:var(--danger)" onclick="cancelJob('${j.id}')">✕ Cancel</button>`:""}
        ${isErr?`<button class="mini-btn" style="border-color:var(--danger);color:var(--danger)" onclick="event.stopPropagation();openJobDetailModal('${j.id}')">⚠ Inspect Error</button>`:""}
        ${(isErr || j.status==="cancelled")?`<button class="mini-btn" style="border-color:var(--primary);color:var(--primary)" onclick="event.stopPropagation();restartJobFromQueue('${j.id}')">↻ Restart</button>`:""}
        ${isDone?`<button class="mini-btn" style="border-color:var(--primary);color:var(--primary)" onclick="openQueuedOutput('${j.id}',false)">▶ Play / Open</button>`:""}
        ${isDone && j.outputMediaType==="video"?`<button class="mini-btn" onclick="openQueuedOutput('${j.id}',true)">✂ Edit / Cut</button>`:""}
        ${isDone && isMedia?`<button class="mini-btn" onclick="optimizeQueuedOutput('${j.id}','compress')">🗜</button><button class="mini-btn" onclick="optimizeQueuedOutput('${j.id}','upscale')">✨</button>`:""}
        ${isDone && j.outputDir?`<button class="mini-btn" onclick="goToQueuedOutputFolder('${j.id}')">📂 Folder</button>`:""}
      </div>
    `;
    box.appendChild(card);
  });
}
let _activeJobDetailId = "";
function openJobDetailModal(jobId){
  const j = (state.jobs||[]).find(x=>x.id===jobId);
  if(!j) return;
  _activeJobDetailId = j.id;
  document.getElementById("jobDetailTitle").textContent = j.title || "Render Job";
  document.getElementById("jobDetailSub").textContent = `Status: ${(j.status||"").toUpperCase()} • Target: ${j.execNote||"This PC"} • Progress: ${Math.round(Number(j.progressPct||0))}%`;
  const errBlock = j.error
    ? `<div style="display:flex;flex-direction:column;gap:4px">
         <div style="font-size:11px;font-weight:700;color:var(--danger)">Full Error Details</div>
         <pre id="jobDetailErrPre" style="margin:0;padding:10px;border-radius:8px;background:#1a0d0f;border:1px solid #57282e;color:#ffb4b4;font-size:11.5px;white-space:pre-wrap;word-break:break-word;max-height:220px;overflow:auto;user-select:text">${escHtml(j.error)}</pre>
       </div>`
    : `<div style="font-size:12px;color:var(--muted)">${escHtml(j.message || "No errors reported.")}</div>`;
  document.getElementById("jobDetailBody").innerHTML = `
    <div style="font-size:11px;color:var(--muted);display:flex;flex-direction:column;gap:4px;background:var(--card);padding:10px;border-radius:8px;border:1px solid var(--border)">
      <div><strong>Job ID:</strong> <span style="user-select:text">${escHtml(j.id)}</span></div>
      <div><strong>Source:</strong> <span style="word-break:break-all;user-select:text">${escHtml(j.sourcePath||j.sourceName||"—")}</span></div>
      ${j.outputPath ? `<div><strong>Output:</strong> <span style="word-break:break-all;user-select:text">${escHtml(j.outputPath)}</span></div>` : ""}
    </div>
    ${errBlock}
    <div style="display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap;margin-top:4px">
      ${j.error ? `<button class="mini-btn" onclick="copyJobDetailError()">Copy Error</button>` : ""}
      <button class="pill-btn primary" onclick="restartJobFromQueue('${j.id}', true)">↻ Restart Job</button>
      <button class="pill-btn" onclick="closeDialog('jobDetailModal')">Close</button>
    </div>
  `;
  openDialog("jobDetailModal");
}
async function copyJobDetailError(){
  const txt = document.getElementById("jobDetailErrPre")?.textContent || "";
  if(!txt) return;
  try{
    await navigator.clipboard.writeText(txt);
    showToast("Error copied to clipboard");
  }catch{
    showToast("Select the error text to copy");
  }
}
async function restartJobFromQueue(jobId, closeAfter=false){
  try{
    const res = await sysFetch("/api/jobs/retry", {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({id: jobId})
    });
    if(res && res.snapshot) applyJobsSnapshot(res.snapshot);
    else await refreshJobs(true);
    if(res && res.job && res.job.type==="edit") state.activeStudioJobId = res.job.id;
    if(closeAfter) closeDialog("jobDetailModal");
    showToast("Job restarted in Render Queue");
  }catch(e){
    showToast("Restart failed: " + (e.message || e));
  }
}
async function resolveQueuedFileItem(j){
  const ext = (j.outputName.split(".").pop()||"").toLowerCase();
  let found = null;
  if(j.outputDir){
    try{
      const d = await hostApi(j.hostId || state.localHostId, "/api/list?" + new URLSearchParams({path:j.outputDir,sort:"name",order:"asc",filter:"all"}).toString(), {silent:true});
      found = (d.files||[]).find(f=>f.path===j.outputPath || f.name===j.outputName) || null;
    }catch{}
  }
  return found || {
    name: j.outputName || "Output",
    path: j.outputPath,
    sizeBytes: j.newSizeBytes || 0,
    mediaType: j.outputMediaType || "video",
    extension: ext,
    isDir: false,
    meta: {}
  };
}
async function openQueuedOutput(jobId, openStudio=false){
  const j = (state.jobs||[]).find(x=>x.id===jobId);
  if(!j || !j.outputPath) return;
  const hid = j.hostId || state.localHostId;
  const item = await resolveQueuedFileItem(j);
  if(hid !== state.activeHostId){ await selectHost(hid, j.outputDir || ""); }
  openFileViewer(item, openStudio, hid);
}
async function optimizeQueuedOutput(jobId, tab){
  const j = (state.jobs||[]).find(x=>x.id===jobId);
  if(!j || !j.outputPath) return;
  const hid = j.hostId || state.localHostId;
  const item = await resolveQueuedFileItem(j);
  openOptimizeModal([item], tab, hid);
}
async function goToQueuedOutputFolder(jobId){
  const j = (state.jobs||[]).find(x=>x.id===jobId);
  if(!j || !j.outputDir) return;
  const hid = j.hostId || state.localHostId;
  if(hid !== state.activeHostId){
    await selectHost(hid, j.outputDir);
  }else{
    await loadFolder(j.outputDir);
  }
  const f = (state.files||[]).find(x=>x.path===j.outputPath || x.name===j.outputName);
  if(f) setFocusedFile(f);
  showToast("Opened folder: " + j.outputDir);
}
function hostUrl(hostId, route){
  if(!hostId || hostId===state.localHostId) return route;
  return `/api/fleet/proxy?hostId=${encodeURIComponent(hostId)}&route=${encodeURIComponent(route)}`;
}
function hostMediaUrl(hostId, route, qsObj){
  const q = new URLSearchParams(Object.assign({}, qsObj, {token: state.token})).toString();
  if(!hostId || hostId===state.localHostId) return `${route}?${q}`;
  return `/api/fleet/proxy?hostId=${encodeURIComponent(hostId)}&route=${encodeURIComponent(route + "?" + q)}&token=${encodeURIComponent(state.token)}`;
}
async function hostApi(hostId, route, opts={}){ return sysFetch(hostUrl(hostId, route), opts); }

async function initApp(){
  initDesktopChrome();
  applyVisualPrefs();
  syncTreeSortButton();
  renderFilters();
  try{
    const bs = await fetch("/api/desktop/bootstrap");
    if(bs.ok){
      const d = await bs.json();
      state.token = d.token;
      state.localHostId = d.localHostId;
      state.localDeviceName = d.deviceName;
      state.localPin = d.pin;
      state.localIps = d.ips || [];
      state.favorites = d.favorites || [];
      state.gdrive = d.gdrive || null;
      state.cloudProviders = d.cloudProviders || [];
      buildHostList(d.fleetHosts || []);
      renderCloudSection();
      renderFavoritesStrip();
      applyJobsSnapshot(d.jobs || {jobs:[]});
      await selectHost(state.hosts[0].hostId);
      if(prefs.autoCheckUpdates !== false) setTimeout(() => checkPcUpdate(false, true), 2500);
      return;
    }
  }catch{}
  if(state.token){
    try{
      const ping = await sysFetch("/api/ping");
      state.localHostId = ping.hostId; state.localDeviceName = ping.deviceName;
      state.hosts = [{hostId:ping.hostId, name:ping.deviceName, label:ping.deviceName, os:ping.os||"Windows", isLocal:true}];
      refreshJobs(true);
      await selectHost(ping.hostId);
      return;
    }catch{}
  }
  document.getElementById("lanLoginModal").classList.add("open");
}

function buildHostList(fleet){
  const local = {hostId:state.localHostId, name:state.localDeviceName, label:state.localDeviceName + " (This PC)", os:"Windows", isLocal:true, ip:state.localIps[0]||"127.0.0.1", port:48720};
  state.hosts = [local, ...fleet.filter(h=>h.hostId!==state.localHostId)];
}

async function pairLanBrowser(){
  const pin=document.getElementById("lanPinInput").value.trim();
  const res=await fetch("/api/pair",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({pin,clientName:"Web Browser"})});
  if(!res.ok){document.getElementById("lanErr").textContent="Invalid PIN";return}
  const d=await res.json();
  state.token=d.token; localStorage.setItem("dv_web_token",state.token);
  document.getElementById("lanLoginModal").classList.remove("open");
  state.localHostId=d.hostId; state.localDeviceName=d.deviceName;
  state.hosts=[{hostId:d.hostId,name:d.deviceName,label:d.deviceName,os:d.os||"Windows",isLocal:true}];
  refreshJobs(true);
  await selectHost(d.hostId);
}

function positionCtxMenu(menu, ev){
  const pad = 8;
  const mw = menu.offsetWidth || 235;
  const mh = menu.offsetHeight || 340;
  let x = ev.clientX;
  let y = ev.clientY;
  if(x + mw > window.innerWidth - pad) x = Math.max(pad, window.innerWidth - mw - pad);
  if(y + mh > window.innerHeight - pad) y = Math.max(pad, Math.min(ev.clientY - mh, window.innerHeight - mh - pad));
  menu.style.left = Math.max(pad, x) + "px";
  menu.style.top = Math.max(pad, y) + "px";
}

function showTargetCtxMenu(ev, hostId, path, label, kind="folder", cloudId=""){
  ev.preventDefault(); ev.stopPropagation();
  const menu=document.getElementById("ctxMenu");
  const openAction = path
    ? (hostId===state.activeHostId ? `loadFolder(${JSON.stringify(path)})` : `selectHost(${JSON.stringify(hostId)},${JSON.stringify(path)})`)
    : `selectHost(${JSON.stringify(hostId)})`;
  let html = `<button class="ctx-item" onclick='hideCtx();${openAction}'>Open ${kind==="device"?"Device":(label||"Here")}</button>`;
  html += `<button class="ctx-item" onclick='hideCtx();openInSplitView(${JSON.stringify(hostId)},${JSON.stringify(path)})'>◫ Open in Split View</button>`;
  if(path){
    html += `<button class="ctx-item" onclick='hideCtx();toggleFavoriteCurrentFolder(${JSON.stringify(path)},${JSON.stringify(label||path)},${JSON.stringify(hostId)})'>★ Pin / Unpin Favorite</button>`;
  }
  if(state.selected.size>0 && path){
    html += `<button class="ctx-item" onclick='hideCtx();dropItemsInto(${JSON.stringify(hostId)},${JSON.stringify(path)},{hostId:state.activeHostId,paths:Array.from(state.selected)},false)'>Copy ${state.selected.size} Selected Here</button>`;
    html += `<button class="ctx-item" onclick='hideCtx();dropItemsInto(${JSON.stringify(hostId)},${JSON.stringify(path)},{hostId:state.activeHostId,paths:Array.from(state.selected)},true)'>Move ${state.selected.size} Selected Here</button>`;
  }
  if(kind==="cloud"){
    html += `<button class="ctx-item" onclick='hideCtx();openCloudModal()'>Manage Cloud Apps...</button>`;
    if(cloudId && cloudId.startsWith("cloud_")){
      html += `<button class="ctx-item danger" onclick='hideCtx();removeCloudProvider(${JSON.stringify(cloudId)})'>Disconnect Storage Tab</button>`;
    }
  }
  menu.innerHTML = html;
  menu.classList.add("open");
  positionCtxMenu(menu, ev);
}

function wireDropTarget(el, destHostId, destPath){
  el.ondragover=(ev)=>{
    if(ev.dataTransfer?.types?.includes("application/x-deckvault-items")){
      ev.preventDefault(); ev.stopPropagation();
      el.classList.add("drop-target");
    }
  };
  el.ondragleave=()=>el.classList.remove("drop-target");
  el.ondrop=(ev)=>{
    el.classList.remove("drop-target");
    const raw=ev.dataTransfer?.getData("application/x-deckvault-items");
    if(!raw) return;
    ev.preventDefault(); ev.stopPropagation();
    try{
      const payload=JSON.parse(raw);
      dropItemsInto(destHostId, destPath, payload, !!ev.shiftKey);
    }catch{}
  };
}

async function dropItemsInto(destHostId, destPath, payload, move){
  const srcHostId=payload?.hostId || state.activeHostId;
  const paths=(payload?.paths || []).filter(Boolean);
  if(!paths.length || !destPath) return;
  try{
    if(srcHostId===destHostId){
      await hostApi(destHostId,"/api/file/transfer",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({paths,destinationDir:destPath,mode:move?"move":"copy",conflict:"rename"})});
    }else{
      await sysFetch("/api/fleet/relay",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sourceHostId:srcHostId,targetHostId:destHostId,paths,destinationDir:destPath,move})});
    }
    showToast((move?"Moved ":"Copied ")+paths.length+" item(s) -> "+destPath);
    clearSelection();
    if(state.currentPath) await loadFolder(state.currentPath);
    if(state.split.open && state.split.currentPath) await loadSplitFolder(state.split.currentPath);
  }catch(e){showToast("Transfer failed: "+e.message)}
}

function renderCloudSection(){
  const sec=document.getElementById("cloudStripSection");
  if(sec) sec.style.display = (!state.activeHostId || state.activeHostId===state.localHostId) ? "" : "none";
  const row=document.getElementById("cloudStripRow");
  if(!row) return;
  if(state.activeHostId && state.activeHostId!==state.localHostId){ row.innerHTML=""; return; }
  row.innerHTML="";
  const list=state.cloudProviders || [];
  const hasGdrive = list.some(c=>c.provider==="gdrive");
  if(!hasGdrive){
    const gd=document.createElement("button");
    gd.className="cloud-tab";
    gd.innerHTML=`<span>☁</span><span>Google Drive</span><span style="color:var(--muted);font-size:10px">Setup</span>`;
    gd.onclick=()=>openCloudModal();
    gd.oncontextmenu=(ev)=>showTargetCtxMenu(ev, state.localHostId, state.gdrive?.savedDir||"", "Google Drive", "cloud");
    row.appendChild(gd);
  }
  const icons={gdrive:"☁ Google Drive",onedrive:"☁ OneDrive",dropbox:"📦 Dropbox",icloud:"☁ iCloud",mega:"M MEGA",box:"📁 Box",nextcloud:"☁ Nextcloud"};
  list.forEach(c=>{
    const b=document.createElement("button");
    const active = state.activeHostId===state.localHostId && state.currentPath && c.path && state.currentPath.toLowerCase().startsWith(c.path.toLowerCase());
    b.className="cloud-tab"+(active?" active":"");
    const lbl=icons[c.provider] || ("☁ "+c.name);
    const freeStr = c.freeBytes>0 ? `<span style="color:var(--muted);font-size:10px">${fmt(c.freeBytes)}</span>` : "";
    b.innerHTML=`<span>${c.provider==="custom"?"🗂 "+c.name:lbl}</span>${freeStr}`;
    b.title=c.path;
    b.onclick=()=>{
      if(state.activeHostId===state.localHostId) loadFolder(c.path);
      else selectHost(state.localHostId, c.path);
    };
    b.oncontextmenu=(ev)=>showTargetCtxMenu(ev, state.localHostId, c.path, c.name, "cloud", c.id);
    wireDropTarget(b, state.localHostId, c.path);
    row.appendChild(b);
  });
}

async function openCloudModal(){
  try{
    const [gd, cl] = await Promise.all([sysFetch("/api/gdrive/status"), sysFetch("/api/cloud/list")]);
    state.gdrive = gd; state.cloudProviders = cl.cloudProviders || []; renderCloudSection();
  }catch{}
  const body=document.getElementById("cloudModalBody");
  const curList=state.cloudProviders || [];
  body.innerHTML=`
    <div class="section-card">
      <strong style="font-size:13px">Detected & Connected Cloud Drives</strong>
      ${!curList.length ? `<div style="font-size:12px;color:var(--muted)">No synced cloud drive folders detected automatically yet.</div>` : curList.map(c=>`
        <div class="list-row" style="cursor:default">
          <strong style="font-size:12px;min-width:110px">${c.name}</strong>
          <span style="font-size:11px;color:var(--muted);flex:1;word-break:break-all">${c.path} ${c.freeBytes>0?"("+fmt(c.freeBytes)+" free)":""}</span>
          <button class="mini-btn" onclick="closeDialog('cloudModal');selectHost(state.localHostId,${JSON.stringify(c.path)})">Open</button>
          <button class="mini-btn" onclick="closeDialog('cloudModal');openInSplitView(state.localHostId,${JSON.stringify(c.path)})">Split View</button>
          ${c.custom?`<button class="mini-btn" onclick="removeCloudProvider(${JSON.stringify(c.id)})">Remove</button>`:""}
        </div>
      `).join("")}
    </div>
    <div class="section-card">
      <strong style="font-size:13px">Connect Dropbox, OneDrive, Google Drive, iCloud, MEGA or Network/Storage Folder</strong>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <select class="input" id="cloudProvType" style="padding:6px 9px">
          <option value="gdrive">Google Drive</option>
          <option value="dropbox">Dropbox</option>
          <option value="onedrive">OneDrive</option>
          <option value="icloud">iCloud Drive</option>
          <option value="mega">MEGA</option>
          <option value="box">Box</option>
          <option value="nextcloud">Nextcloud</option>
          <option value="custom">Custom / NAS / External</option>
        </select>
        <input class="input" id="cloudNameIn" placeholder="Tab Name (e.g. Dropbox)" style="width:150px"/>
        <input class="input" id="cloudPathIn" placeholder="Local or mounted path (e.g. C:\\Users\\...\\Dropbox or I:\\My Drive)" style="flex:1;min-width:220px"/>
        <button class="pill-btn primary" onclick="connectCloudProvider()">+ Connect</button>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;font-size:11px;color:var(--muted)">
        <a href="https://drive.google.com/drive/my-drive" target="_blank" style="color:var(--primary)">Open Google Drive Web</a>
        <span>•</span>
        <a href="https://www.dropbox.com/home" target="_blank" style="color:var(--primary)">Open Dropbox Web</a>
        <span>•</span>
        <a href="https://onedrive.live.com/" target="_blank" style="color:var(--primary)">Open OneDrive Web</a>
        <span>•</span>
        <a href="https://www.icloud.com/iclouddrive" target="_blank" style="color:var(--primary)">Open iCloud Web</a>
      </div>
    </div>
    <div class="section-card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
        <strong style="font-size:13px">Google Drive via rclone (No Linked / Synced PC Folder)</strong>
        <span class="job-badge" style="${state.gdrive?.rcloneAvailable ? ((state.gdrive?.rcloneRemotes||[]).length ? "background:#183424;color:var(--success)" : "background:var(--primary-container);color:var(--primary)") : "background:#3a191d;color:var(--danger)"}">
          ${state.gdrive?.rcloneAvailable ? ((state.gdrive?.rcloneRemotes||[]).length ? "Connected: " + escHtml((state.gdrive.rcloneRemotes||[]).join(", ")) : "rclone Ready • Sign In Needed") : "rclone Not Installed"}
        </span>
      </div>
      <div style="font-size:11px;color:var(--muted)">
        Create a folder directly on Google Drive and upload files to it without linking or syncing any folder on your PC.
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
        <input class="input" id="gdRemoteModalIn" placeholder="e.g. gdrive:My Uploads" value="${escHtml(state.gdrive?.savedRemote||"")}" style="flex:1;min-width:190px"/>
        <button class="mini-btn" onclick="refreshRcloneFolders('gdRemoteModalIn','gdRemoteFolderSel')">Load Drive Folders</button>
        <button class="pill-btn primary" onclick="saveRcloneFromCloud()">Use rclone Target</button>
      </div>
      <div id="gdRemoteFolderRow" style="display:none;gap:8px;flex-wrap:wrap;align-items:center">
        <select class="input" id="gdRemoteFolderSel" style="flex:1;min-width:190px;padding:6px 9px" onchange="if(this.value)document.getElementById('gdRemoteModalIn').value=this.value">
          <option value="">Choose an existing Google Drive folder...</option>
        </select>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
        <input class="input" id="gdNewFolderModalIn" placeholder="New unlinked Drive folder name (e.g. Clips 2026)" style="flex:1;min-width:190px"/>
        <button class="pill-btn" onclick="createRcloneFolder('gdNewFolderModalIn','gdRemoteModalIn')">+ Create Folder on Drive</button>
        <button class="pill-btn" onclick="startRcloneSetup()">${(state.gdrive?.rcloneRemotes||[]).length ? "Reconnect Google Drive" : "Sign In to Google Drive"}</button>
      </div>
    </div>
    <div class="section-card">
      <strong style="font-size:13px">Google Drive Local / Synced Folder Target (Optional)</strong>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <input class="input" id="gdDirModalIn" placeholder="e.g. I:\\My Drive\\DeckVault Backup" value="${(state.gdrive?.savedDir||"").replace(/"/g,'&quot;')}" style="flex:1;min-width:200px"/>
        <button class="pill-btn" onclick="saveGDriveFromCloud()">Use Local Folder</button>
      </div>
    </div>
  `;
  document.getElementById("cloudModal").classList.add("open");
}

async function connectCloudProvider(){
  const provider=document.getElementById("cloudProvType").value;
  const name=document.getElementById("cloudNameIn").value.trim() || document.getElementById("cloudProvType").selectedOptions[0].text;
  const path=document.getElementById("cloudPathIn").value.trim();
  if(!path){ showToast("Enter a folder or drive path"); return; }
  try{
    const res=await sysFetch("/api/cloud/connect",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({provider,name,path})});
    state.cloudProviders=res.cloudProviders||[];
    renderCloudSection();
    await openCloudModal();
    showToast("Connected "+name);
  }catch(e){showToast("Could not connect: "+e.message)}
}

async function removeCloudProvider(id){
  try{
    const res=await sysFetch("/api/cloud/remove",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id})});
    state.cloudProviders=res.cloudProviders||[];
    renderCloudSection();
    if(document.getElementById("cloudModal").classList.contains("open")) await openCloudModal();
    showToast("Disconnected storage tab");
  }catch(e){showToast(e.message)}
}

async function saveGDriveFromCloud(){
  const savedDir=document.getElementById("gdDirModalIn").value.trim();
  state.gdrive=await sysFetch("/api/gdrive/configure",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({savedDir, preferRclone:false})});
  showToast("Google Drive local backup folder saved");
}

async function saveRcloneFromCloud(){
  const savedRemote=(document.getElementById("gdRemoteModalIn")?.value || "").trim();
  if(!savedRemote){ showToast("Enter an rclone remote/folder (e.g. gdrive:Uploads)"); return; }
  state.gdrive=await sysFetch("/api/gdrive/configure",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({savedRemote, preferRclone:true})});
  showToast("rclone upload target saved: " + (state.gdrive.savedRemote || savedRemote));
}

async function startRcloneSetup(){
  try{
    const res=await sysFetch("/api/gdrive/rclone/setup",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name:"gdrive"})});
    showToast(res.message || "Opened Google Drive sign-in window");
  }catch(e){ showToast("rclone sign-in failed: "+e.message); }
}

async function refreshRcloneFolders(remoteInputId, selectId){
  const rem=(document.getElementById(remoteInputId)?.value || "").trim();
  const qs=rem ? ("?remote="+encodeURIComponent(rem)) : "";
  try{
    const res=await sysFetch("/api/gdrive/rclone/folders"+qs);
    const row=document.getElementById("gdRemoteFolderRow");
    const sel=document.getElementById(selectId);
    if(!res.ok){
      showToast(res.error || "Could not list Google Drive folders");
      return;
    }
    if(sel){
      sel.innerHTML = `<option value="">Choose a folder on ${escHtml(res.remote||"Google Drive")} (${(res.folders||[]).length} found)...</option>` +
        (res.folders||[]).map(f=>`<option value="${escHtml(f)}">${escHtml(f)}</option>`).join("");
    }
    if(row) row.style.display="flex";
    showToast(`Loaded ${(res.folders||[]).length} Google Drive folder(s)`);
  }catch(e){ showToast("Folder list failed: "+e.message); }
}

async function createRcloneFolder(folderInputId, remoteInputId){
  const folder=(document.getElementById(folderInputId)?.value || "").trim();
  const remote=(document.getElementById(remoteInputId)?.value || "").trim();
  if(!folder){ showToast("Enter a folder name to create on Google Drive"); return; }
  try{
    const res=await sysFetch("/api/gdrive/rclone/mkdir",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({folder, remote, saveAsTarget:true})});
    if(res.gdrive) state.gdrive=res.gdrive;
    const remEl=document.getElementById(remoteInputId);
    if(remEl && res.destination) remEl.value=res.destination;
    const fldEl=document.getElementById(folderInputId);
    if(fldEl) fldEl.value="";
    showToast("Created & selected Drive folder: " + res.destination);
    if(document.getElementById("cloudModal")?.classList.contains("open")) await openCloudModal();
  }catch(e){ showToast("Create folder failed: "+e.message); }
}

function renderHostBars(){
  const rail = document.getElementById("railHosts"), sw = document.getElementById("hostSwitchRow");
  rail.innerHTML=""; sw.innerHTML="";
  state.hosts.forEach(h=>{
    const active = h.hostId===state.activeHostId, lbl = h.label || h.name;
    const b=document.createElement("button");
    b.className="rail-btn"+(active?" active":""); b.textContent=lbl.slice(0,8); b.title=lbl+" (Right-click for Split View)";
    b.onclick=()=>selectHost(h.hostId);
    b.oncontextmenu=(ev)=>showTargetCtxMenu(ev, h.hostId, "", lbl, "device");
    rail.appendChild(b);

    const c=document.createElement("button");
    c.className="chip"+(active?" active":""); c.innerHTML=`<span class="dot"></span>${lbl}`;
    c.title="Left-click to open • Right-click for Split View";
    c.onclick=()=>selectHost(h.hostId);
    c.oncontextmenu=(ev)=>showTargetCtxMenu(ev, h.hostId, "", lbl, "device");
    sw.appendChild(c);
  });
  const cur = state.hosts.find(h=>h.hostId===state.activeHostId) || state.hosts[0];
  if(cur){
    document.getElementById("activeHostIcon").textContent=devBadge(cur.os, cur.label||cur.name);
    document.getElementById("activeHostTitle").textContent=cur.label||cur.name;
    document.getElementById("activeHostSub").textContent=`${cur.os||"Device"} • ${cur.ip||"LAN"}`;
    document.getElementById("titleStatusPill").textContent=`${cur.label||cur.name} • ${state.hosts.length} Device(s)`;
  }
  const luHosts = document.getElementById("lumenRailHosts");
  if(luHosts){
    luHosts.innerHTML = "";
    const preset = prefs?.surfaceStyle === "lumen_creator" ? "creator" : "studio";
    state.hosts.forEach(h=>{
      const active = h.hostId===state.activeHostId, lbl = h.label || h.name;
      const osLow = String(h.os||"").toLowerCase();
      const icName = osLow.includes("android") ? "android" : osLow.includes("ios") ? "phone" : "desktop";
      const iconHtml = window.LumenIcons ? window.LumenIcons.svg(icName, preset, 17) : "";
      const btn = document.createElement("button");
      btn.className = "lu-nav-item" + (active ? " active" : "");
      btn.innerHTML = `${iconHtml}<span>${escHtml(lbl)}</span><span class="lu-nav-dot"></span>`;
      btn.title = `${lbl} (${h.os||"LAN"})`;
      btn.onclick = ()=>selectHost(h.hostId);
      btn.oncontextmenu = (ev)=>showTargetCtxMenu(ev, h.hostId, "", lbl, "device");
      luHosts.appendChild(btn);
    });
  }
}

let _hostSwitchGen = 0;
let _rootsAbort = null;
async function selectHost(hostId, targetPath=""){
  const myGen = ++_hostSwitchGen;
  if(_rootsAbort){ try{ _rootsAbort.abort(); }catch{} }
  if(_navAbort){ try{ _navAbort.abort(); }catch{} }
  if(_treeAbort){ try{ _treeAbort.abort(); }catch{} }
  _rootsAbort = new AbortController();
  const hObj = state.hosts.find(h=>h.hostId===hostId);
  const hLabel = hObj ? (hObj.label||hObj.name) : "Device";

  state.activeHostId = hostId;
  state.activeHostOs = String(hObj?.os || "").toLowerCase();
  state.iosPhotosStatus = "";
  state.iosPhotosAuthorized = null;
  state.spaceHogs = false;
  state.galleryMode = false;
  syncRailActive("browse");
  state.drives = [];
  state.quickFolders = [];
  state.folders = [];
  state.files = [];
  state.currentPath = "";
  state.parentPath = "";
  state.focusedFile = null;
  clearSelection();
  renderHostBars();
  renderDriveAndQuickStrips();
  renderBreadcrumbs("", `Connecting to ${hLabel}...`);
  const area = document.getElementById("browserArea");
  if(area){
    area.querySelectorAll("img").forEach(im=>{ try{ im.removeAttribute("src"); }catch{} });
    area.innerHTML = `<div style="padding:48px;text-align:center;color:var(--muted)">Connecting to ${escHtml(hLabel)}...</div>`;
  }
  const treeBox = document.getElementById("treeList");
  if(treeBox) treeBox.innerHTML = `<div style="padding:12px;font-size:12px;color:var(--muted)">Connecting...</div>`;

  try{
    const r = await hostApi(hostId, "/api/roots", {signal:_rootsAbort.signal, busyLabel:`Connecting to ${hLabel}...`});
    if(myGen !== _hostSwitchGen || state.activeHostId !== hostId) return;
    state.drives = r.drives || []; state.quickFolders = r.quickFolders || []; state.spaceSaved = r.spaceSavedBytes || 0;
    state.activeHostOs = String(r.os || hObj?.os || "").toLowerCase();
    state.iosPhotosStatus = r.photosStatus || "";
    state.iosPhotosAuthorized = (typeof r.photosAuthorized === "boolean") ? r.photosAuthorized : null;
    if(hostId === state.localHostId && r.cloudProviders){ state.cloudProviders = r.cloudProviders; }
    updateSavedBadge(); renderDriveAndQuickStrips();
    if(state.activeHostOs === "ios" && state.iosPhotosAuthorized === false){
      showToast("iPhone Photos permission is " + (state.iosPhotosStatus || "not granted") + " — enable Full Access on iPhone Settings → Apps → DeckVault → Photos", 7000);
    }
    const iosAllPhotosPath = state.activeHostOs === "ios"
      ? (state.quickFolders.find(q=>q.path==="/Photos Library")?.path || (state.drives.find(d=>d.path==="/Photos Library")?.path) || "")
      : "";
    const first = targetPath || iosAllPhotosPath || (state.quickFolders.find(q=>q.name==="Videos")?.path) || (state.quickFolders[0]?.path) || (state.drives[0]?.path) || "";
    if(first){
      await loadFolder(first);
    }else{
      renderBreadcrumbs("", hLabel);
      if(area) area.innerHTML = `<div style="padding:48px;text-align:center;color:var(--muted)">No drives or folders reported by ${escHtml(hLabel)}</div>`;
      if(treeBox) treeBox.innerHTML = "";
    }
  }catch(e){
    if(e?.name === "AbortError" || myGen !== _hostSwitchGen) return;
    renderBreadcrumbs("", `${hLabel} Offline`);
    if(treeBox) treeBox.innerHTML = `<div style="padding:12px;font-size:12px;color:var(--danger)">Device unreachable</div>`;
    if(area) area.innerHTML = `
      <div style="padding:48px 20px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:12px">
        <div style="font-size:15px;font-weight:700;color:var(--danger)">Could not reach ${escHtml(hLabel)}</div>
        <div style="font-size:12px;color:var(--muted);max-width:440px">${escHtml(e.message||"Connection failed")}. Check that DeckVault is open on that device and connected to the same Wi-Fi.</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">
          <button class="pill-btn primary" onclick='selectHost(${JSON.stringify(hostId)},${JSON.stringify(targetPath)})'>Retry</button>
          ${hostId!==state.localHostId?`<button class="pill-btn" onclick='selectHost(state.localHostId)'>Back to This PC</button>`:""}
        </div>
      </div>`;
    showToast("Could not reach "+hLabel+": "+e.message);
  }
}

function updateSavedBadge(){
  const p=document.getElementById("savedPill");
  if(state.spaceSaved>0){p.style.display="";document.getElementById("savedText").textContent=fmt(state.spaceSaved)}
  else p.style.display="none";
  const lf=document.getElementById("lumenRailFootText");
  if(lf) lf.textContent=`Online · ${state.spaceSaved>0?fmt(state.spaceSaved):"0 B"} saved`;
}

function renderDriveAndQuickStrips(){
  const drRow=document.getElementById("drivesStripRow"); drRow.innerHTML="";
  drRow.style.display = prefs.showDriveStrips ? "flex" : "none";
  if(prefs.showDriveStrips) state.drives.forEach(d=>{
    const total=Math.max(1,d.totalBytes||1), free=Math.max(0,d.freeBytes||0), used=Math.max(0,total-free), pct=Math.min(100,Math.round(used*100/total));
    const el=document.createElement("div");
    el.className="drive-strip"+(state.currentPath.toLowerCase().startsWith(d.path.toLowerCase())?" active":"");
    el.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:11px;font-weight:700"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${d.name}</span><span style="color:var(--muted);flex-shrink:0">${pct}%</span></div><div style="display:flex;justify-content:space-between;align-items:baseline;gap:6px;margin:2px 0 3px"><span style="font-size:13px;font-weight:800;color:var(--primary)">${fmt(free)} free</span><span style="font-size:10px;color:var(--muted);flex-shrink:0">${fmt(total)}</span></div><div class="bar" style="height:5px"><div style="width:${pct}%;background:var(--primary)"></div></div>`;
    el.title=`${d.name}: ${fmt(free)} free of ${fmt(total)} (${pct}% used) • Click to open • Right-click for Split View`;
    el.onclick=()=>loadFolder(d.path);
    el.oncontextmenu=(ev)=>showTargetCtxMenu(ev, state.activeHostId, d.path, d.name, "drive");
    wireDropTarget(el, state.activeHostId, d.path);
    drRow.appendChild(el);
  });
  const qRow=document.getElementById("quickRow"); qRow.innerHTML="";
  qRow.style.display = prefs.showQuickFolders ? "flex" : "none";
  if(prefs.showQuickFolders) state.quickFolders.forEach(q=>{
    const c=document.createElement("button");
    c.className="chip"+(state.currentPath===q.path?" active":""); c.textContent=q.name;
    c.onclick=()=>loadFolder(q.path);
    c.oncontextmenu=(ev)=>showTargetCtxMenu(ev, state.activeHostId, q.path, q.name, "folder");
    wireDropTarget(c, state.activeHostId, q.path);
    qRow.appendChild(c);
  });
  renderFavoritesStrip();
  renderCloudSection();
  renderDropZonesSection();
}

function getDropZones(){
  try{ return JSON.parse(localStorage.getItem("dv_drop_zones_v1")||"[]"); }catch{ return []; }
}
function saveDropZones(list){
  localStorage.setItem("dv_drop_zones_v1", JSON.stringify(list));
}
function renderDropZonesSection(){
  const row=document.getElementById("dropZonesRow");
  if(!row) return;
  row.innerHTML="";
  const all=getDropZones();
  const visible=all.filter(z=>!z.hostId || z.hostId===state.activeHostId);
  if(!visible.length){
    row.innerHTML=`<span style="font-size:10px;color:var(--muted)">Click + New or + Pin, then drag files or folders onto a pill to Move (Shift+Drop = Copy).</span>`;
    return;
  }
  visible.forEach(z=>{
    const wrap=document.createElement("div");
    const active = z.hostId===state.activeHostId && z.path===state.currentPath;
    wrap.className="chip"+(active?" active":"");
    wrap.style.cssText="display:inline-flex;align-items:center;gap:5px;cursor:pointer;max-width:100%";
    wrap.title=`Drop files/folders here to Move to ${z.path} (Shift+Drop = Copy) • Click to Open`;
    const _dzIco = (isLumenStyle(prefs?.surfaceStyle) && window.LumenIcons) ? window.LumenIcons.svg("pin", prefs.surfaceStyle==="lumen_creator"?"creator":"studio", 13) : "📁";
    wrap.innerHTML=`<span style="display:inline-flex;align-items:center;gap:5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${_dzIco}<span>${escHtml(z.name)}</span></span><span data-rm="1" style="opacity:.65;font-size:11px;padding-left:2px" title="Unpin">×</span>`;
    wrap.onclick=(ev)=>{
      if(ev.target?.dataset?.rm){
        ev.stopPropagation();
        saveDropZones(getDropZones().filter(x=>!(x.hostId===z.hostId && x.path===z.path)));
        renderDropZonesSection();
        return;
      }
      if(z.hostId===state.activeHostId) loadFolder(z.path);
      else selectHost(z.hostId, z.path);
    };
    wrap.oncontextmenu=(ev)=>showTargetCtxMenu(ev, z.hostId||state.activeHostId, z.path, z.name, "folder");
    wireDropTarget(wrap, z.hostId||state.activeHostId, z.path);
    row.appendChild(wrap);
  });
}
async function createAndPinDropZone(){
  const parent = state.currentPath || state.drives[0]?.path || "";
  if(!parent){ showToast("Open a drive or folder first"); return; }
  const name = await dvPrompt(`Create folder inside ${parent} & pin as Drop Zone:`, "", "Create & Pin");
  if(!name || !name.trim()) return;
  try{
    const res = await hostApi(state.activeHostId, "/api/folder/create", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({parentDir: parent, name: name.trim()})
    });
    const newPath = res.path || (parent.replace(/[\\/]+$/,"") + (parent.includes("\\")?"\\":"/") + name.trim());
    const list = getDropZones().filter(x=>!(x.hostId===state.activeHostId && x.path===newPath));
    list.push({hostId: state.activeHostId, path: newPath, name: name.trim()});
    saveDropZones(list);
    renderDropZonesSection();
    if(state.currentPath) await loadFolder(state.currentPath);
    showToast(`Created & pinned "${name.trim()}"`);
  }catch(e){ showToast("Create failed: "+e.message); }
}
function pinCurrentDropZone(){
  if(!state.currentPath){ showToast("Open a folder first"); return; }
  const parts = state.currentPath.replace(/[\\/]+$/,"").split(/[\\/]/);
  const name = parts[parts.length-1] || state.currentPath;
  const list = getDropZones().filter(x=>!(x.hostId===state.activeHostId && x.path===state.currentPath));
  list.push({hostId: state.activeHostId, path: state.currentPath, name});
  saveDropZones(list);
  renderDropZonesSection();
  showToast(`Pinned "${name}" to Organize Drop Zones`);
}

function renderFavoritesStrip(){
  const row=document.getElementById("favStripRow");
  if(!row) return;
  row.innerHTML="";
  if(!state.favorites || !state.favorites.length){ row.style.display="none"; return; }
  row.style.display="flex";
  state.favorites.forEach(fav=>{
    const b=document.createElement("button");
    const active = fav.hostId===state.activeHostId && fav.path===state.currentPath;
    b.className="chip"+(active?" active":"");
    b.title=`${fav.hostName}: ${fav.path} (Right-click for Split View)`;
    b.textContent=`★ ${fav.name} (${fav.hostName.split(" ")[0]})`;
    b.onclick=()=>{
      if(fav.hostId===state.activeHostId) loadFolder(fav.path);
      else selectHost(fav.hostId, fav.path);
    };
    b.oncontextmenu=(ev)=>showTargetCtxMenu(ev, fav.hostId, fav.path, fav.name, "folder");
    wireDropTarget(b, fav.hostId, fav.path);
    row.appendChild(b);
  });
}

function updateFavButtonState(){
  const btn=document.getElementById("favCurBtn");
  if(!btn) return;
  const isFav = state.favorites.some(x=>x.hostId===state.activeHostId && x.path===state.currentPath);
  btn.textContent = isFav ? "★ Favorited" : "☆ Favorite";
  btn.classList.toggle("primary", isFav);
}

async function toggleFavoriteCurrentFolder(pathOverride="", nameOverride="", hostOverride=""){
  const targetPath = pathOverride || state.currentPath;
  if(!targetPath) return;
  const hid = hostOverride || state.activeHostId;
  const curHost = state.hosts.find(h=>h.hostId===hid) || {hostId:hid, name:"Device", os:"Device"};
  try{
    const res = await sysFetch("/api/favorites/toggle", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({hostId:curHost.hostId, hostName:curHost.label||curHost.name, os:curHost.os, path:targetPath, name:nameOverride})
    });
    state.favorites = res.favorites || [];
    updateFavButtonState();
  syncFolderEditsChip(); renderFavoritesStrip();
    showToast(res.added ? "Added to Favorites" : "Removed from Favorites");
  }catch(e){showToast("Favorite failed: "+e.message)}
}

function renderBreadcrumbs(pathStr, label=""){
  const el=document.getElementById("breadcrumbs"); el.innerHTML="";
  document.getElementById("topUpBtn").disabled = !state.parentPath;
  document.getElementById("treeUpBtn").disabled = !state.parentPath;
  if(label){ el.innerHTML=`<span class="crumb last">${label}</span>`; return; }
  const sep = pathStr.includes("\\") ? "\\" : "/";
  const rawParts = pathStr.split(/[\\/]+/).filter(Boolean);
  let acc = sep === "/" ? "/" : "";
  rawParts.forEach((seg, idx)=>{
    if(sep==="\\") acc = idx===0 ? seg+"\\" : acc + (acc.endsWith("\\")?"":"\\") + seg;
    else acc = acc==="/" ? "/"+seg : acc+"/"+seg;
    const target = acc;
    const b=document.createElement("button");
    b.className="crumb"+(idx===rawParts.length-1?" last":"");
    b.textContent=seg;
    b.onclick=()=>loadFolder(target);
    el.appendChild(b);
  });
}

let _navAbort = null;
let _treeAbort = null;
function resetBrowserScroll(id="browserArea"){ const el=document.getElementById(id); if(el) el.scrollTop=0; }
async function loadFolder(path, opts={}){
  if(_navAbort){ try{ _navAbort.abort(); }catch{} }
  if(_treeAbort){ try{ _treeAbort.abort(); }catch{} }
  _navAbort = new AbortController();
  const sig = _navAbort.signal;
  const reqGen = _hostSwitchGen;
  const reqHostId = state.activeHostId;
  state.currentPath=path; state.spaceHogs=false; state.galleryMode=false; state.browserRenderLimit=180; syncRailActive("browse"); clearSelection(); renderDriveAndQuickStrips();
  const [sortBy, order] = prefs.sort.split(":");
  const q = document.getElementById("searchBox").value.trim();
  const qs = new URLSearchParams({path, sort:sortBy, order, filter:state.filter});
  if(q) qs.set("q", q);
  if(state.recursive) qs.set("recursive", "1");
  const fetchOpts = opts.silent ? {silent:true, signal:sig} : {busyLabel: state.recursive ? "Scanning subfolders..." : "Loading folder...", signal:sig};
  try{
    const d = await hostApi(reqHostId, "/api/list?" + qs.toString(), fetchOpts);
    if(reqGen !== _hostSwitchGen || reqHostId !== state.activeHostId) return;
    state.folders=d.folders||[]; state.files=d.files||[]; state.parentPath=d.parentPath||"";
    if(typeof d.diskFreeBytes==="number" && d.diskTotalBytes>0){
      const curLow=(d.path||path).toLowerCase();
      const dr=state.drives.find(x=>curLow.startsWith((x.path||"").toLowerCase()));
      if(dr){ dr.freeBytes=d.diskFreeBytes; dr.totalBytes=d.diskTotalBytes; renderDriveAndQuickStrips(); }
    }
    renderBreadcrumbs(d.path||path, state.recursive ? (q ? `Subfolders + "${q}"` : "All Underneath") : "");
    updateFooter(`${state.folders.length} folders • ${state.files.length} files${state.recursive?" (incl. subfolders)":""} • ${fmt(d.totalSizeBytes)}`);
  }catch(e){
    if(e?.name === "AbortError" || reqGen !== _hostSwitchGen || reqHostId !== state.activeHostId) return;
    throw e;
  }
  loadTree(path);
  renderBrowser();
  if(!opts.preserveScroll) resetBrowserScroll("browserArea");
  if(state.focusedFile){
    const refreshed = state.files.find(x=>x.path===state.focusedFile.path);
    if(refreshed){ state.focusedFile = refreshed; renderInspector(); }
  }
  updateFavButtonState();
  syncFolderEditsChip();
  refreshGlobalProgressUI();
}

function updateFooter(leftTxt){
  document.getElementById("footerLeft").textContent = leftTxt;
  const ip = state.localIps[0] || "127.0.0.1";
  document.getElementById("footerRight").textContent = `Sharing http://${ip}:48720  •  PIN: ${state.localPin||"—"}`;
}

function syncTreeSortButton(){
  const btn = document.getElementById("treeSortBtn");
  if(!btn) return;
  const labels = { size: "Size", date: "Date", name: "Name" };
  btn.textContent = labels[state.treeSort] || "Size";
  btn.classList.toggle("primary", state.treeSort !== "size");
}

function sortTreeChildren(list, mode){
  return [...(list || [])].sort((a,b)=>{
    if(mode === "name") return (a.name||"").localeCompare(b.name||"", undefined, {sensitivity:"base"});
    if(mode === "date") return ((Number(b.modifiedMs)||0) - (Number(a.modifiedMs)||0)) || (a.name||"").localeCompare(b.name||"", undefined, {sensitivity:"base"});
    return ((Number(b.sizeBytes)||0) - (Number(a.sizeBytes)||0)) || (a.name||"").localeCompare(b.name||"", undefined, {sensitivity:"base"});
  });
}

function renderTree(reqHostId = state.activeHostId){
  const box=document.getElementById("treeList");
  if(!box) return;
  box.innerHTML="";
  const tfBtn=document.getElementById("treeFilesBtn");
  if(tfBtn) tfBtn.classList.toggle("primary", !!prefs.showTreeFiles);
  const children = sortTreeChildren(state.treeChildren || [], state.treeSort);
  if(children.length > 0){
    document.getElementById("treeCurInfo").textContent=state.parentPath ? "Subfolder" : "Drive Root";
    children.forEach(ch=>{
      const row=document.createElement("button"); row.className="tree-row";
      const pct=Math.max(2, Math.min(100, Math.round(ch.percentOfParent||0)));
      const rightMeta = state.treeSort === "date" ? (ch.modifiedMs ? fmtDateTime(ch.modifiedMs) : "—") : fmt(ch.sizeBytes);
      const isLu = isLumenStyle(prefs?.surfaceStyle);
      const fIco = (isLu && window.LumenIcons)
        ? `<span class="tree-row-ico">${window.LumenIcons.svg("folder", prefs.surfaceStyle==="lumen_creator"?"creator":"studio", 15)}</span>`
        : `<span style="color:var(--primary)">📁</span>`;
      const sizeHtml = (prefs.showTreeCounts || state.treeSort === "date") ? `<span class="${isLu?"tree-row-size":""}" ${isLu?"":'style="color:var(--muted);font-size:10px;white-space:nowrap"'}>${rightMeta}</span>` : "";
      const barHtml = prefs.showTreeCounts ? `<div class="bar" style="height:${isLu?2:3}px;margin:0"><div style="width:${pct}%"></div></div>` : "";
      row.title = `${ch.name} • ${fmt(ch.sizeBytes)}${ch.modifiedMs ? " • " + fmtDateTime(ch.modifiedMs) : ""}`;
      row.innerHTML=`<div class="tree-row-top">${fIco}<span class="tree-row-name">${escHtml(ch.name)}</span>${sizeHtml}</div>${barHtml}`;
      row.onclick=()=>loadFolder(ch.path);
      row.oncontextmenu=(ev)=>showCtxMenu(ev, {name:ch.name, path:ch.path, isDir:true}, reqHostId);
      wireDropTarget(row, reqHostId, ch.path);
      box.appendChild(row);
    });
  }else if(prefs.showTreeFiles && (state.files || []).length > 0){
    document.getElementById("treeCurInfo").textContent=`${state.files.length} files`;
    const sorted = [...state.files].sort((a,b)=>{
      if(state.treeSort === "name") return (a.name||"").localeCompare(b.name||"", undefined, {sensitivity:"base"});
      if(state.treeSort === "date") return ((Number(b.modifiedMs)||0) - (Number(a.modifiedMs)||0)) || (a.name||"").localeCompare(b.name||"", undefined, {sensitivity:"base"});
      return ((Number(b.sizeBytes)||0) - (Number(a.sizeBytes)||0)) || (a.name||"").localeCompare(b.name||"", undefined, {sensitivity:"base"});
    });
    sorted.forEach(f=>{
      const row=document.createElement("button"); row.className="tree-row tree-file-row";
      const thUrl = f.mediaType==="video"
        ? hostMediaUrl(reqHostId, "/api/video/thumbnail", {path:f.path, w:160})
        : (f.mediaType==="image" ? hostMediaUrl(reqHostId, "/api/image", {path:f.path, w:160}) : "");
      const thEl = thUrl
        ? `<img class="tree-file-thumb" loading="lazy" decoding="async" src="${thUrl}" draggable="false"/>`
        : `<div class="tree-file-thumb">${escHtml((f.extension||"FILE").toUpperCase().slice(0,5))}</div>`;
      const dtTxt = ((prefs.showDates || state.treeSort === "date") && f.modifiedMs) ? ` • ${fmtDateTime(f.modifiedMs)}` : "";
      row.innerHTML=`${thEl}<div style="flex:1;min-width:0;text-align:left"><div class="tree-row-name" title="${escHtml(f.name)}">${escHtml(f.name)}</div><div style="font-size:10px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${fmt(f.sizeBytes)}${dtTxt}</div></div>`;
      row.onclick=()=>{ setFocusedFile(f); openFileViewer(f, false); };
      row.oncontextmenu=(ev)=>showCtxMenu(ev, f, reqHostId);
      box.appendChild(row);
    });
  }else{
    document.getElementById("treeCurInfo").textContent=state.parentPath ? "Subfolder" : "Drive Root";
    box.innerHTML=`<div style="padding:14px 8px;color:var(--muted);font-size:11px;text-align:center">No subfolders</div>`;
  }
  box.scrollTop = 0;
}

async function loadTree(path){
  if(_treeAbort){ try{ _treeAbort.abort(); }catch{} }
  _treeAbort = new AbortController();
  const reqGen = _hostSwitchGen;
  const reqHostId = state.activeHostId;
  const reqSort = state.treeSort;
  const reqPath = path;
  try{
    const t = await hostApi(reqHostId, "/api/tree?" + new URLSearchParams({path, sort:reqSort}).toString(), {silent:true, signal:_treeAbort.signal});
    if(reqGen !== _hostSwitchGen || reqHostId !== state.activeHostId || reqSort !== state.treeSort || reqPath !== state.currentPath) return;
    state.treeChildren = t.children || [];
    renderTree(reqHostId);
  }catch{}
}

function renderFilters(){
  const items=[["all","All"],["media","Media"],["video","Video"],["image","Images"],["audio","Audio"],["large","100MB+"]];
  const r=document.getElementById("filterRow"); r.innerHTML="";
  items.forEach(([k,lbl])=>{
    const b=document.createElement("button");
    b.className="chip"+(state.filter===k?" active":""); b.textContent=lbl;
    b.onclick=()=>{state.filter=k;renderFilters();resetBrowserScroll("browserArea");if(state.galleryMode)loadAllFilesGallery(false);else if(state.currentPath)loadFolder(state.currentPath)};
    r.appendChild(b);
  });
}

function attachCardScrubber(tw, sbUrl, durationMs, frameUrlFn){
  if(!tw || !sbUrl) return;
  const sbh = tw.querySelector(".sb-hover");
  const sbb = tw.querySelector(".sb-bar");
  const sbbf = tw.querySelector(".sb-bar-fill");
  const sbt = tw.querySelector(".sb-time");
  const sbl = tw.querySelector(".sb-loading");
  if(!sbh) return;
  let sbArmed = false, sbLoaded = false, sbFailed = false, sbTimer = null, frameTimer = null, activeSbImg = null, lastFrac = 0;
  const durSec = Math.max(0, (durationMs || 0) / 1000);
  const paintFrame = (frac) => {
    lastFrac = frac;
    if(sbbf) sbbf.style.width = (frac * 100).toFixed(2) + "%";
    if(sbb) sbb.style.display = "block";
    if(sbt){
      sbt.style.display = "block";
      sbt.textContent = durSec > 0 ? `${fmtDur(frac * durationMs)} / ${fmtDur(durationMs)}` : `${Math.round(frac * 100)}%`;
    }
    if(durSec > 0) tw.dataset.scrubSec = (frac * durSec).toFixed(2);
    if(sbFailed && frameUrlFn && durationMs > 0){
      if(frameTimer) clearTimeout(frameTimer);
      frameTimer = setTimeout(() => {
        if(!sbArmed) return;
        const ms = Math.max(0, Math.round(lastFrac * durationMs));
        const fUrl = frameUrlFn(ms);
        const fi = new Image();
        fi.onload = () => {
          if(!sbArmed) return;
          if(sbl) sbl.style.display = "none";
          sbh.style.backgroundImage = `url("${fUrl}")`;
          sbh.style.backgroundSize = "cover";
          sbh.style.backgroundPosition = "center";
          sbh.style.display = "block";
        };
        fi.src = fUrl;
      }, 120);
      return;
    }
    if(!sbLoaded) return;
    if(sbl) sbl.style.display = "none";
    const sidx = Math.floor(frac * 25), col = sidx % 5, row = Math.floor(sidx / 5);
    sbh.style.display = "block";
    sbh.style.backgroundPosition = `${col * 25}% ${row * 25}%`;
  };
  tw.onmouseenter = (ev) => {
    const rect = tw.getBoundingClientRect();
    lastFrac = Math.max(0, Math.min(0.999, (ev.clientX - rect.left) / Math.max(1, rect.width)));
    sbTimer = setTimeout(() => {
      sbArmed = true;
      if(!sbLoaded && sbl) sbl.style.display = "block";
      paintFrame(lastFrac);
      if(!sbLoaded && !sbFailed && !activeSbImg){
        const img = new Image();
        activeSbImg = img;
        img.onload = () => {
          activeSbImg = null;
          sbLoaded = true;
          sbh.style.backgroundImage = `url("${sbUrl}")`;
          sbh.style.backgroundSize = "500% 500%";
          if(sbArmed) paintFrame(lastFrac);
        };
        img.onerror = () => {
          activeSbImg = null;
          sbFailed = true;
          if(sbl) sbl.style.display = "none";
          if(sbArmed) paintFrame(lastFrac);
        };
        img.src = sbUrl;
      }
    }, 220);
  };
  tw.onmousemove = (mv) => {
    const rect = tw.getBoundingClientRect();
    const frac = Math.max(0, Math.min(0.999, (mv.clientX - rect.left) / Math.max(1, rect.width)));
    lastFrac = frac;
    if(sbArmed) paintFrame(frac);
  };
  tw.onmouseleave = () => {
    if(sbTimer){ clearTimeout(sbTimer); sbTimer = null; }
    if(frameTimer){ clearTimeout(frameTimer); frameTimer = null; }
    if(activeSbImg && !sbLoaded){
      activeSbImg.onload = null;
      activeSbImg.onerror = null;
      try{ activeSbImg.src = ""; }catch{}
      activeSbImg = null;
    }
    sbArmed = false;
    delete tw.dataset.scrubSec;
    sbh.style.display = "none";
    if(sbb) sbb.style.display = "none";
    if(sbt) sbt.style.display = "none";
    if(sbl) sbl.style.display = "none";
  };
}

function loadMoreBrowserItems(add=180){
  const area = document.getElementById("browserArea");
  const prevScroll = area ? area.scrollTop : 0;
  state.browserRenderLimit = (state.browserRenderLimit || 180) + Number(add || 180);
  renderBrowser();
  if(area) area.scrollTop = prevScroll;
}

function setLumenHeroSize(px){
  const clamped = Math.max(88, Math.min(340, Math.round(Number(px) || 164)));
  prefs.lumenHeroHeightPx = clamped;
  prefs.lumenHeroCollapsed = false;
  savePrefs();
  document.body.classList.remove("lu-overview-collapsed");
  renderBrowser();
}

function buildLumenOverviewNode(){
  const preset = prefs.surfaceStyle === "lumen_creator" ? "creator" : "studio";
  const ico = (n, sz=15) => window.LumenIcons ? window.LumenIcons.svg(n, preset, sz) : "";
  const wrap = document.createElement("div");
  const totalCap = (state.drives||[]).reduce((a,d)=>a+(Number(d.totalBytes)||0),0);
  const totalFree = (state.drives||[]).reduce((a,d)=>a+(Number(d.freeBytes)||0),0);
  const collapsed = !!prefs.lumenHeroCollapsed;
  const heroH = Math.max(88, Math.min(340, Number(prefs.lumenHeroHeightPx || 164)));
  const titleFs = Math.max(24, Math.min(54, Math.round(heroH * 0.24)));
  const heroPy = Math.max(10, Math.min(28, Math.round(heroH * 0.12)));
  const curHost = state.hosts.find(h=>h.hostId===state.activeHostId);
  const curName = curHost ? (curHost.label||curHost.name) : "This PC";
  const hero = document.createElement("div");
  hero.className = "lumen-hero" + (collapsed ? " collapsed" : "");
  hero.style.setProperty("--lu-hero-h", heroH + "px");
  hero.style.setProperty("--lu-hero-fs", titleFs + "px");
  hero.style.setProperty("--lu-hero-py", heroPy + "px");
  const sizeKey = heroH <= 118 ? "s" : (heroH >= 220 ? "l" : "m");
  hero.innerHTML = `<div class="lumen-hero-art"></div>
    <div class="lumen-hero-inner">
      <div class="lumen-hero-row">
        <div class="lumen-hero-eyebrow">${escHtml(curName)} · ${state.hosts.length} Device(s) Paired · ${(state.drives||[]).length} Drive(s)</div>
        <div class="lumen-hero-ctrls">
          ${collapsed?"":`<div class="lumen-size-seg" role="group" aria-label="Overview Size"><button class="${sizeKey==='s'?'active':''}" onclick="setLumenHeroSize(102)" title="Compact Overview">S</button><button class="${sizeKey==='m'?'active':''}" onclick="setLumenHeroSize(164)" title="Standard Overview">M</button><button class="${sizeKey==='l'?'active':''}" onclick="setLumenHeroSize(248)" title="Large Overview">L</button></div>`}
          <button class="mini-btn" onclick="prefs.lumenHeroCollapsed=!prefs.lumenHeroCollapsed;savePrefs();document.body.classList.toggle('lu-overview-collapsed',!!prefs.lumenHeroCollapsed);renderBrowser()">${collapsed?"Show Overview":"Hide Overview"}</button>
        </div>
      </div>
      <div class="lumen-hero-full">
        <div class="lumen-hero-title">${fmt(totalFree)} Free</div>
        <div class="lumen-hero-sub" style="margin-top:3px">${totalCap>0?fmt(totalCap)+" total capacity · ":""}${state.files.length} item(s) in current folder</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:${heroH<125?6:11}px">
          <button class="pill-btn primary" onclick="openGatherModal()">${ico("spark",15)}<span>Gather Media</span></button>
          <button class="pill-btn" onclick="openFolderDuplicatesModal()">${ico("copy",15)}<span>Find Duplicates</span></button>
          <button class="pill-btn" onclick="openAllDrives()">${ico("layers",15)}<span>All Drives</span></button>
        </div>
      </div>
    </div>`;
  wrap.appendChild(hero);

  if(!collapsed){
    const rz = document.createElement("div");
    rz.className = "lumen-hero-resizer";
    rz.title = "Drag to resize Overview bigger or smaller";
    rz.onmousedown = (ev) => {
      ev.preventDefault();
      ev.stopPropagation();
      const startY = ev.clientY;
      const startH = hero.getBoundingClientRect().height || heroH;
      rz.classList.add("dragging");
      document.body.style.cursor = "ns-resize";
      const onMove = (me) => {
        const nh = Math.max(88, Math.min(340, Math.round(startH + (me.clientY - startY))));
        prefs.lumenHeroHeightPx = nh;
        hero.style.setProperty("--lu-hero-h", nh + "px");
        hero.style.setProperty("--lu-hero-fs", Math.max(24, Math.min(54, Math.round(nh * 0.24))) + "px");
        hero.style.setProperty("--lu-hero-py", Math.max(10, Math.min(28, Math.round(nh * 0.12))) + "px");
      };
      const onUp = () => {
        rz.classList.remove("dragging");
        document.body.style.cursor = "";
        savePrefs();
        window.removeEventListener("mousemove", onMove);
        window.removeEventListener("mouseup", onUp);
      };
      window.addEventListener("mousemove", onMove);
      window.addEventListener("mouseup", onUp);
    };
    wrap.appendChild(rz);
  }

  if(!collapsed && (state.drives||[]).length){
    const grid = document.createElement("div");
    grid.className = "lumen-stats-grid";
    (state.drives||[]).forEach(d=>{
      const dPath = String(d.path || "");
      const tot=Math.max(1,Number(d.totalBytes)||1), free=Math.max(0,Number(d.freeBytes)||0), used=Math.max(0,tot-free), pct=Math.min(100,Math.round(used*100/tot));
      const active = dPath && state.currentPath.toLowerCase().startsWith(dPath.toLowerCase());
      const c = document.createElement("button");
      c.type = "button";
      c.style.textAlign = "left";
      c.className = "lumen-stat-card" + (active ? " active" : "");
      c.innerHTML = `<div class="lumen-stat-top">${ico(state.activeHostOs==="android"?"android":state.activeHostOs==="ios"?"phone":"desktop",14)}<span>${escHtml(d.name||dPath)}</span></div><div class="lumen-stat-val">${fmt(free)}</div><div class="lumen-stat-bar"><div style="width:${pct}%"></div></div><div class="lumen-stat-sub">${pct}% used · ${fmt(tot)} total</div>`;
      c.title = `Open ${d.name || dPath} (${fmt(free)} free of ${fmt(tot)})`;
      c.onclick = (ev)=>{ ev.stopPropagation(); if(dPath) loadFolder(dPath); };
      c.oncontextmenu = (ev)=>showTargetCtxMenu(ev, state.activeHostId, dPath, d.name||dPath, "drive");
      if(dPath) wireDropTarget(c, state.activeHostId, dPath);
      grid.appendChild(c);
    });
    const sv = document.createElement("button");
    sv.type = "button";
    sv.style.textAlign = "left";
    sv.className = "lumen-stat-card";
    sv.innerHTML = `<div class="lumen-stat-top">${ico("queue",14)}<span>Space Saved</span></div><div class="lumen-stat-val positive">${fmt(state.spaceSaved||0)}</div><div class="lumen-stat-sub">${state.folders.length} subfolder(s) · ${state.files.length} file(s)</div>`;
    sv.onclick = (ev)=>{ ev.stopPropagation(); openAllDrives(); };
    grid.appendChild(sv);
    wrap.appendChild(grid);
  }

  const fb = document.createElement("div");
  fb.className = "lumen-filter-bar";
  const seg = document.createElement("div"); seg.className = "lumen-seg";
  [["all","All"],["media","Media"],["video","Videos"],["image","Images"],["audio","Audio"],["large","100MB+"]].forEach(([k,lbl])=>{
    const b = document.createElement("button");
    b.className = state.filter===k ? "active" : "";
    b.textContent = lbl;
    b.onclick = ()=>{state.filter=k;renderFilters();resetBrowserScroll("browserArea");if(state.galleryMode)loadAllFilesGallery(false);else if(state.currentPath)loadFolder(state.currentPath)};
    seg.appendChild(b);
  });
  fb.appendChild(seg);
  const mp = document.createElement("div"); mp.className = "lumen-meta-pills";
  if(state.activeHostOs==="ios" && state.iosPhotosAuthorized===true && state.iosPhotosStatus!=="limited"){
    mp.innerHTML += `<span class="lumen-pill-tag ok">Photos Full Access</span>`;
  }
  mp.innerHTML += `<span class="lumen-pill-tag">${state.files.length} file${state.files.length===1?"":"s"}</span>`;
  const vToggle = document.createElement("button");
  vToggle.className = "pill-btn";
  vToggle.style.padding = "5px 11px";
  vToggle.innerHTML = `${ico(prefs.viewMode==="gallery"?"menu":"albums",14)}<span>${prefs.viewMode==="gallery"?"Table View":"Card Grid"}</span>`;
  vToggle.onclick = toggleViewMode;
  mp.appendChild(vToggle);
  fb.appendChild(mp);
  wrap.appendChild(fb);
  return wrap;
}

function renderBrowser(){
  const area=document.getElementById("browserArea");
  area.querySelectorAll("img").forEach(im=>{ try{ im.removeAttribute("src"); }catch{} });
  area.innerHTML="";
  area.onscroll = null;
  document.body.classList.toggle("select-mode", !!state.selectMode);
  document.body.classList.toggle("has-selection", state.selected.size>0);
  const isLumen = isLumenStyle(prefs.surfaceStyle);
  const luPreset = prefs.surfaceStyle === "lumen_creator" ? "creator" : "studio";
  if(isLumen && !state.spaceHogs){
    area.appendChild(buildLumenOverviewNode());
  }
  if(state.activeHostOs === "ios"){
    const curP = String(state.currentPath || "");
    const needPermsBanner = (state.iosPhotosAuthorized === false) || (state.iosPhotosStatus === "limited");
    const maybeInDocs = curP.includes("/Documents") || curP.includes("/Saved Videos");
    const emptyPhotosTip = (!state.files.length && (curP.startsWith("/Photos Library") || (maybeInDocs && !state.quickFolders.some(q=>q.path==="/Photos Library"))));
    if(needPermsBanner || emptyPhotosTip){
      const banner = document.createElement("div");
      banner.style.cssText = "margin-bottom:10px;padding:12px 14px;border-radius:12px;border:1px solid var(--border);background:var(--card);display:flex;flex-direction:column;gap:4px;font-size:12px";
      if(state.iosPhotosAuthorized === false){
        banner.style.borderColor = "var(--danger)";
        banner.innerHTML = `<strong style="color:var(--danger)">iPhone Photos Access Not Granted (${escHtml(state.iosPhotosStatus || "not granted")})</strong><span style="color:var(--muted)">On your iPhone, open <b>Settings → Apps → DeckVault → Photos → Full Access</b>, keep DeckVault open on the iPhone screen, then click <b>All Photos &amp; Videos</b> or <b>Rescan</b>.</span>`;
      }else if(state.iosPhotosStatus === "limited"){
        banner.style.borderColor = "var(--primary)";
        banner.innerHTML = `<strong>iPhone Photos Access is Limited</strong><span style="color:var(--muted)">iOS is hiding unshared photos &amp; videos. Open <b>iPhone Settings → Apps → DeckVault → Photos → Full Access</b> to see your entire iPhone library, or mount Files/iCloud folders inside DeckVault on iPhone.</span>`;
      }else{
        banner.innerHTML = `<strong>Browsing iPhone Storage</strong><span style="color:var(--muted)">iPhone Camera Roll lives in <b>All Photos &amp; Videos</b> (<code>/Photos Library</code>) when Photos Full Access is enabled on iPhone (<b>Settings → Apps → DeckVault → Photos → Full Access</b>). <b>Files Documents</b> only contains DeckVault's app container (<code>Saved Videos</code>) plus any external Files/iCloud folders you mount inside the iPhone app. Make sure the latest iPhone build (<code>DeckVault-iOS.ipa</code>) is installed via Sideloadly.</span>`;
      }
      area.appendChild(banner);
    }
  }
  if(state.folders.length>0 && !state.spaceHogs){
    const fStrip=document.createElement("div"); fStrip.className="chip-row"; fStrip.style.marginBottom="12px";
    const fIco = (isLumen && window.LumenIcons) ? window.LumenIcons.svg("folder", luPreset, 14) : "📁";
    state.folders.forEach(f=>{
      const c=document.createElement("button"); c.className="chip";
      c.innerHTML = `${fIco}<span>${escHtml(f.name)}</span><span style="opacity:.65;font-family:var(--mono-font)">${fmt(f.sizeBytes)}</span>`;
      c.onclick=()=>loadFolder(f.path);
      c.oncontextmenu=(ev)=>showCtxMenu(ev, {name:f.name, path:f.path, isDir:true}, state.activeHostId);
      wireDropTarget(c, state.activeHostId, f.path);
      fStrip.appendChild(c);
    });
    area.appendChild(fStrip);
  }
  if(!state.files.length){
    if(state.folders.length > 0 && !state.recursive && !state.spaceHogs){
      area.insertAdjacentHTML("beforeend", `<div style="padding:48px 20px;text-align:center;color:var(--muted);display:flex;flex-direction:column;align-items:center;gap:12px"><div>No direct files in this folder (${state.folders.length} subfolder${state.folders.length===1?"":"s"})</div><button class="pill-btn primary" onclick="toggleRecursive()">Show All Files Underneath</button></div>`);
    }else{
      area.insertAdjacentHTML("beforeend", `<div style="padding:48px;text-align:center;color:var(--muted)">No files match here</div>`);
    }
    return;
  }
  const wrap=document.createElement("div");
  if(prefs.viewMode==="gallery"){
    wrap.className = prefs.gridCols === 0 ? "grid auto" : "grid";
  }else{
    wrap.className = prefs.compactList ? "list-col compact" : "list-col";
    if(isLumen){
      const hdr = document.createElement("div");
      hdr.className = "lumen-table-hdr";
      hdr.innerHTML = `<span>Name</span><span>Type</span><span>Duration</span><span>Size</span><span style="text-align:right">Actions</span>`;
      wrap.appendChild(hdr);
    }
  }

  const pageLimit = Math.max(60, state.browserRenderLimit || 180);
  const visibleFiles = state.files.slice(0, pageLimit);
  const playSvg = (isLumen && window.LumenIcons) ? window.LumenIcons.svg("play", luPreset, 16) : "";
  visibleFiles.forEach((f, idx)=>{
    const sel = state.selected.has(f.path), foc = state.focusedFile?.path===f.path;
    const thumbUrl = f.mediaType==="video"
      ? hostMediaUrl(state.activeHostId, "/api/video/thumbnail", {path:f.path, w:480})
      : (f.mediaType==="image" ? hostMediaUrl(state.activeHostId, "/api/image", {path:f.path, w:480}) : "");
    const sbUrl = (f.mediaType==="video" && prefs.hoverStoryboard)
      ? hostMediaUrl(state.activeHostId, "/api/video/storyboard", {path:f.path, cols:5, rows:5}) : "";

    const el=document.createElement("div");
    el.className=(prefs.viewMode==="gallery"?"media-card":"list-row")+(sel?" selected":"")+(foc?" focused":"");
    el.dataset.path = f.path;
    el.draggable = true;

    if(prefs.viewMode==="gallery"){
      const thHtml = thumbUrl ? `<img loading="lazy" decoding="async" src="${thumbUrl}" draggable="false"/>` : `<span style="color:var(--primary);font-weight:700;font-size:13px">${(f.extension||f.mediaType||"FILE").toUpperCase()}</span>`;
      const playOv = (isLumen && f.mediaType==="video" && playSvg) ? `<div class="lumen-play-ring"><span class="lumen-play-circle">${playSvg}</span></div>` : "";
      const dur = (prefs.showDuration && f.meta?.durationMs) ? `<span class="badge">${fmtDur(f.meta.durationMs)}</span>` : "";
      const resTxt = prefs.showResolution ? fmtRes(f.meta?.width, f.meta?.height) : "";
      const resBadge = resTxt ? `<span class="badge tl">${resTxt}</span>` : "";
      const sbDiv = sbUrl ? `<div class="sb-loading"></div><div class="sb-hover"></div><div class="sb-bar"><div class="sb-bar-fill"></div></div><span class="sb-time"></span>` : "";
      const metaRight = prefs.showDates && f.modifiedMs ? fmtDateTime(f.modifiedMs) : (f.extension||"").toUpperCase();
      const selBtn = isLumen ? "" : `<button class="mini-btn" data-act="sel">${sel?"✓":"Select"}</button>`;
      el.innerHTML=`<div class="sel-check" data-act="sel">${sel?"✓":""}</div><div class="thumb-wrap">${thHtml}${playOv}${sbDiv}${resBadge}${dur}</div><div class="card-body">${prefs.showFilenames?`<div class="card-title" title="${escHtml(f.name)}">${escHtml(f.name)}</div>`:""}<div class="card-meta"><span>${prefs.showSizes?fmt(f.sizeBytes):""}</span><span>${metaRight}</span></div><div class="card-actions">${selBtn}${f.mediaType==="video"?`<button class="mini-btn" data-act="trim">Edit</button>`:""}<button class="mini-btn" data-act="move">Move</button><button class="mini-btn" data-act="more">More</button></div></div>`;
      if(sbUrl) attachCardScrubber(el.querySelector(".thumb-wrap"), sbUrl, f.meta?.durationMs || 0, (ms)=>hostMediaUrl(state.activeHostId, "/api/video/frame", {path:f.path, ms, w:320}));
    }else if(isLumen){
      const thHtml = thumbUrl ? `<img class="list-thumb" loading="lazy" decoding="async" src="${thumbUrl}" draggable="false" style="width:42px;height:28px;border-radius:6px"/>` : `<div class="list-thumb" style="width:42px;height:28px;border-radius:6px">${escHtml((f.extension||"FILE").toUpperCase().slice(0,4))}</div>`;
      const typeLbl = (f.extension||f.mediaType||"file").replace(/^\./,"").toUpperCase();
      const durLbl = f.meta?.durationMs ? fmtDur(f.meta.durationMs) : "—";
      el.innerHTML=`<div class="lu-cell-main"><div class="sel-check" data-act="sel" style="position:static;opacity:${sel?1:0.5};width:18px;height:18px;flex-shrink:0">${sel?"✓":""}</div>${thHtml}<div class="card-title" title="${escHtml(f.name)}">${escHtml(f.name)}</div></div><div><span class="lu-status-pill">${escHtml(typeLbl)}</span></div><span class="lu-cell-mono">${durLbl}</span><span class="lu-cell-mono">${fmt(f.sizeBytes)}</span><div class="lu-cell-acts">${f.mediaType==="video"?`<button class="mini-btn" data-act="trim">Edit</button>`:""}<button class="mini-btn" data-act="move">Move</button><button class="mini-btn" data-act="more">More</button></div>`;
    }else{
      const thHtml = thumbUrl ? `<img class="list-thumb" loading="lazy" decoding="async" src="${thumbUrl}" draggable="false"/>` : `<div class="list-thumb">${(f.extension||"FILE").toUpperCase()}</div>`;
      const dtHtml = (prefs.showDates && f.modifiedMs) ? ` • ${fmtDateTime(f.modifiedMs)}` : "";
      el.innerHTML=`<div class="sel-check" data-act="sel">${sel?"✓":""}</div>${thHtml}<div style="flex:1;min-width:0"><div class="card-title">${f.name}</div><div style="font-size:11px;color:var(--muted)">${fmt(f.sizeBytes)} ${f.meta?.durationMs?"• "+fmtDur(f.meta.durationMs):""} ${f.meta?.height?"• "+fmtRes(f.meta.width,f.meta.height):""}${dtHtml}</div></div><button class="mini-btn" data-act="sel">${sel?"✓ Selected":"Select"}</button>${f.mediaType==="video"?`<button class="mini-btn" data-act="trim">Edit</button>`:""}<button class="mini-btn" data-act="move">Move</button><button class="mini-btn" data-act="more">•••</button>`;
    }

    el.ondragstart=(ev)=>{
      const dragPaths = state.selected.has(f.path) ? Array.from(state.selected) : [f.path];
      if(ev.dataTransfer){
        ev.dataTransfer.effectAllowed = "copyMove";
        ev.dataTransfer.setData("application/x-deckvault-items", JSON.stringify({hostId:state.activeHostId, paths:dragPaths}));
        const absUrl = new URL(hostMediaUrl(state.activeHostId,"/api/stream",{path:f.path}), window.location.origin).href;
        ev.dataTransfer.setData("DownloadURL", `application/octet-stream:${f.name}:${absUrl}`);
      }
    };
    el.onclick=(ev)=>{
      setFocusedFile(f);
      const act = ev.target?.dataset?.act;
      if(act==="sel"){ev.stopPropagation();handleSelectClick(idx, f.path, ev.shiftKey);return}
      if(act==="trim"){ev.stopPropagation();openFileViewer(f, true);return}
      if(act==="move"){ev.stopPropagation();openTransferModal([f], true);return}
      if(act==="more"){ev.stopPropagation();showCtxMenu(ev, f, state.activeHostId);return}
      if(ev.shiftKey){ handleSelectClick(idx, f.path, true); return; }
      if(state.selectMode || state.selected.size>0 || ev.ctrlKey || ev.metaKey){
        handleSelectClick(idx, f.path, false);
      }
    };
    el.ondblclick=(ev)=>{
      if(!ev.target?.dataset?.act && !state.selectMode){
        const tw = el.querySelector(".thumb-wrap");
        const jumpSec = (prefs.clickScrubJump !== false && tw?.dataset?.scrubSec) ? parseFloat(tw.dataset.scrubSec) || 0 : 0;
        openFileViewer(f, false, "", jumpSec);
      }
    };
    el.oncontextmenu=(ev)=>showCtxMenu(ev, f, state.activeHostId);
    wrap.appendChild(el);
  });
  area.appendChild(wrap);
  if(state.files.length > visibleFiles.length){
    const rem = state.files.length - visibleFiles.length;
    const moreBar = document.createElement("div");
    moreBar.style.cssText = "display:flex;align-items:center;justify-content:center;gap:10px;padding:16px 8px;flex-wrap:wrap";
    moreBar.innerHTML = `<span style="font-size:12px;color:var(--muted)">Showing ${visibleFiles.length} of ${state.files.length} items</span><button class="pill-btn primary" onclick="loadMoreBrowserItems(180)">Show +${Math.min(180, rem)} More</button><button class="pill-btn" onclick="loadMoreBrowserItems(${state.files.length})">Show All (${state.files.length})</button>`;
    area.appendChild(moreBar);
    area.onscroll = () => {
      if(area.scrollTop + area.clientHeight >= area.scrollHeight - 280){
        area.onscroll = null;
        loadMoreBrowserItems(180);
      }
    };
  }
}

/* Marquee Rubber-Band Drag Selection on Empty Area */
(()=>{
  const area=document.getElementById("browserArea"), box=document.getElementById("marqueeRect");
  if(!area || !box) return;
  area.addEventListener("mousedown",(ev)=>{
    if(ev.button!==0 || ev.target.closest(".media-card,.list-row,.chip,button,.lumen-hero,.lumen-hero-resizer,.lumen-stats-grid,.lumen-stat-card,.lumen-filter-bar")) return;
    const sx=ev.clientX, sy=ev.clientY;
    let moved=false;
    const baseSel = (ev.ctrlKey||ev.shiftKey) ? new Set(state.selected) : new Set();
    const mm=(m)=>{
      const dx=m.clientX-sx, dy=m.clientY-sy;
      if(!moved && Math.hypot(dx,dy)<6) return;
      moved=true;
      const l=Math.min(sx,m.clientX), t=Math.min(sy,m.clientY), w=Math.abs(dx), h=Math.abs(dy);
      box.style.cssText=`display:block;left:${l}px;top:${t}px;width:${w}px;height:${h}px`;
      const mr={left:l,top:t,right:l+w,bottom:t+h};
      const next=new Set(baseSel);
      area.querySelectorAll(".media-card[data-path],.list-row[data-path]").forEach(card=>{
        const cr=card.getBoundingClientRect();
        const hit = !(cr.right<mr.left || cr.left>mr.right || cr.bottom<mr.top || cr.top>mr.bottom);
        if(hit) next.add(card.dataset.path);
      });
      state.selected = next;
      area.querySelectorAll(".media-card[data-path],.list-row[data-path]").forEach(card=>{
        const s=next.has(card.dataset.path);
        card.classList.toggle("selected", s);
        const ck=card.querySelector(".sel-check");
        if(ck) ck.textContent = s ? "✓" : "";
      });
      updateSelBar();
    };
    const mu=()=>{
      box.style.display="none";
      window.removeEventListener("mousemove",mm);
      window.removeEventListener("mouseup",mu);
    };
    window.addEventListener("mousemove",mm);
    window.addEventListener("mouseup",mu);
  });
})();

function setFocusedFile(f){
  state.focusedFile = f;
  renderInspector();
  const grid = document.getElementById("browserArea");
  if(grid){
    let targetEl = null;
    grid.querySelectorAll("[data-path]").forEach(el=>{
      const match = !!f && el.dataset.path === f.path;
      el.classList.toggle("focused", match);
      if(match) targetEl = el;
    });
    if(targetEl) targetEl.scrollIntoView({block:"nearest", behavior:"smooth"});
  }
}
function renderInspector(){
  const box=document.getElementById("inspBody");
  const f = state.focusedFile;
  if(!f){ box.innerHTML=`<div style="color:var(--muted)">Single-click a file to inspect metadata, drag out to another app, or double-click to play / edit.</div>`; return; }
  const m = f.meta || {};
  const th = f.mediaType==="video"
    ? `<img decoding="async" src="${hostMediaUrl(state.activeHostId,"/api/video/thumbnail",{path:f.path,w:420})}" style="width:100%;border-radius:11px;background:#000"/>`
    : (f.mediaType==="image" ? `<img decoding="async" src="${hostMediaUrl(state.activeHostId,"/api/image",{path:f.path,w:420})}" style="width:100%;border-radius:11px;background:#000"/>` : "");
  const canOpt = f.mediaType==="video" || f.mediaType==="image";
  box.innerHTML = `
    ${th}
    <strong style="font-size:13px;word-break:break-word">${f.name}</strong>
    <div style="display:flex;gap:5px;flex-wrap:wrap">
      <button class="pill-btn primary" onclick='openFileViewer(state.focusedFile,false)'>Open / Play</button>
      ${f.mediaType==="video"?`<button class="pill-btn" onclick='openInPopoutPlayer(state.focusedFile.path, state.activeHostId)'>⤢ Pop-Out</button>`:""}
      ${f.mediaType==="video"?`<button class="pill-btn" onclick='openFileViewer(state.focusedFile,true)'>Cut / Crop</button>`:""}
      ${canOpt?`<button class="mini-btn" onclick='openOptimizeModal([state.focusedFile],"compress")'>Compress</button>`:""}
      ${canOpt?`<button class="mini-btn" onclick='openOptimizeModal([state.focusedFile],"upscale")'>Upscale</button>`:""}
      <button class="mini-btn" onclick='openTransferModal([state.focusedFile],true)'>Move</button>
      <button class="mini-btn" onclick='openTransferModal([state.focusedFile],false)'>Copy</button>
      <button class="mini-btn" onmousedown='startNativeExternalDrag(event,[state.focusedFile.path])' onclick='copyFilesToWindowsClipboard(state.activeHostId,[state.focusedFile.path])'>⤢ Drag / App</button>
      <button class="mini-btn" onclick='backupPathsToGDrive([state.focusedFile.path])'>G-Drive</button>
      <button class="mini-btn" onclick='renamePrompt(state.focusedFile)'>Rename</button>
      <button class="mini-btn" style="color:var(--danger)" onclick='deletePaths([state.focusedFile.path],false)'>♻ Recycle</button>
      <button class="mini-btn" style="color:var(--danger)" onclick='deletePaths([state.focusedFile.path],true)'>✕ Del Forever</button>
    </div>
    <div>
      <div class="kv-row"><span>Size</span><b>${fmt(f.sizeBytes)}</b></div>
      ${f.modifiedMs?`<div class="kv-row"><span>Modified</span><b>${fmtDateTime(f.modifiedMs)}</b></div>`:""}
      <div class="kv-row"><span>Type</span><b>${f.mediaType.toUpperCase()} (${(f.extension||"—").toUpperCase()})</b></div>
      ${m.durationMs?`<div class="kv-row"><span>Duration</span><b>${fmtDur(m.durationMs)}</b></div>`:""}
      ${m.width?`<div class="kv-row"><span>Resolution</span><b>${m.width} × ${m.height}</b></div>`:""}
      ${m.fps?`<div class="kv-row"><span>FPS</span><b>${m.fps.toFixed(2)}</b></div>`:""}
      ${m.videoCodec?`<div class="kv-row"><span>Video Codec</span><b>${m.videoCodec}</b></div>`:""}
      ${m.audioCodec?`<div class="kv-row"><span>Audio Codec</span><b>${m.audioCodec}</b></div>`:""}
      ${m.bitrate?`<div class="kv-row"><span>Bitrate</span><b>${(m.bitrate/1e6).toFixed(2)} Mbps</b></div>`:""}
      <div class="kv-row"><span>Path</span><b>${f.path}</b></div>
    </div>
    ${state.activeHostId===state.localHostId?`<button class="mini-btn" onclick='revealLocal(state.focusedFile.path)'>Show in Windows Explorer</button>`:""}
  `;
}

async function revealLocal(path){ await sysFetch("/api/system/reveal",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({path})}); }

function showCtxMenu(ev, item, hostOverride=""){
  ev.preventDefault(); ev.stopPropagation();
  const hid = hostOverride || state.activeHostId;
  const fromSplit = (hostOverride && hostOverride===state.split.hostId && state.split.open && ev.target?.closest("#splitPane"));
  const menu=document.getElementById("ctxMenu");
  if(item.isDir){
    menu.innerHTML=`
      <button class="ctx-item" onclick='hideCtx();${fromSplit?`loadSplitFolder(${JSON.stringify(item.path)})`:`loadFolder(${JSON.stringify(item.path)})`}'>Open Folder</button>
      <button class="ctx-item" onclick='hideCtx();openInSplitView(${JSON.stringify(hid)},${JSON.stringify(item.path)})'>◫ Open in Split View</button>
      <button class="ctx-item" onclick='hideCtx();openFolderDuplicatesModal(${JSON.stringify(item.path)},${JSON.stringify(hid)})'>👯 Find Duplicates in Folder...</button>
      <button class="ctx-item" onclick='hideCtx();toggleFavoriteCurrentFolder(${JSON.stringify(item.path)},${JSON.stringify(item.name)},${JSON.stringify(hid)})'>★ Pin / Unpin Favorite</button>
      <button class="ctx-item" onclick='hideCtx();openTransferModal([${JSON.stringify(item)}],true,${JSON.stringify(hid)})'>Move Folder...</button>
      <button class="ctx-item" onclick='hideCtx();openTransferModal([${JSON.stringify(item)}],false,${JSON.stringify(hid)})'>Copy Folder...</button>
      <button class="ctx-item" onclick='hideCtx();backupPathsToGDrive([${JSON.stringify(item.path)}],${JSON.stringify(hid)})'>Back Up to Google Drive</button>
      <button class="ctx-item danger" onclick='hideCtx();deletePaths([${JSON.stringify(item.path)}],false,${!!fromSplit},${JSON.stringify(hid)})'>♻ Move Folder to Recycle Bin</button>
      <button class="ctx-item danger" onclick='hideCtx();deletePaths([${JSON.stringify(item.path)}],true,${!!fromSplit},${JSON.stringify(hid)})'>✕ Permanently Delete Folder</button>
    `;
  }else{
    if(!fromSplit) state.focusedFile = item;
    const canOpt = item.mediaType==="video" || item.mediaType==="image";
    const ctxPaths = (!fromSplit && state.selected.has(item.path) && state.selected.size>1) ? Array.from(state.selected) : [item.path];
    const selVideos = (!fromSplit && state.selected.size>=2) ? getSelectedFiles().filter(x=>x.mediaType==="video") : [];
    menu.innerHTML=`
      <button class="ctx-item" onclick='hideCtx();openFileViewer(${JSON.stringify(item)},false,${JSON.stringify(hid)})'>Open / Play</button>
      ${canOpt?`<button class="ctx-item" onclick='hideCtx();openPathInExternalPlayer(${JSON.stringify(item.path)},${JSON.stringify(hid)})'>▶ Open in VLC / External Player</button>`:""}
      ${item.mediaType==="video"?`<button class="ctx-item" onclick='hideCtx();openInPopoutPlayer(${JSON.stringify(item.path)},${JSON.stringify(hid)})'>⤢ Pop-Out Video Player</button>`:""}
      ${item.mediaType==="video"?`<button class="ctx-item" onclick='hideCtx();openFileViewer(${JSON.stringify(item)},true,${JSON.stringify(hid)})'>Cut, Rotate & Crop Studio</button>`:""}
      ${item.mediaType==="image"?`<button class="ctx-item" onclick='hideCtx();openImageOverlay(${JSON.stringify(item)},${JSON.stringify(hid)},true)'>✂️ Cut & Edit Pic Studio</button>`:""}
      ${canOpt?`<button class="ctx-item" onclick='hideCtx();openOptimizeModal([${JSON.stringify(item)}],"compress",${JSON.stringify(hid)})'>🗜 Compress & Estimate Size...</button>`:""}
      ${canOpt?`<button class="ctx-item" onclick='hideCtx();openOptimizeModal([${JSON.stringify(item)}],"upscale",${JSON.stringify(hid)})'>✨ Upscale & Enhance...</button>`:""}
      ${item.mediaType==="video"?`<button class="ctx-item" onclick='hideCtx();queueExtractAudio(${JSON.stringify(item)},${JSON.stringify(hid)},false)'>🎵 Extract Audio to Queue</button>`:""}
      ${item.mediaType==="video"?`<button class="ctx-item" onclick='hideCtx();queueExportGif(${JSON.stringify(item)},${JSON.stringify(hid)},false)'>🎞 Export GIF (First 15s) to Queue</button>`:""}
      ${selVideos.length>=2?`<button class="ctx-item" onclick='hideCtx();mergeSelectedVideos()'>🎞 Merge ${selVideos.length} Videos...</button>`:""}
      <button class="ctx-item" onclick='hideCtx();openTransferModal([${JSON.stringify(item)}],true,${JSON.stringify(hid)})'>Move To Device / Folder...</button>
      <button class="ctx-item" onclick='hideCtx();openTransferModal([${JSON.stringify(item)}],false,${JSON.stringify(hid)})'>Copy To Device / Folder...</button>
      <button class="ctx-item" onclick='hideCtx();copyFilesToWindowsClipboard(${JSON.stringify(hid)},${JSON.stringify(ctxPaths)})'>Copy File(s) to App Clipboard (Ctrl+C)</button>
      <button class="ctx-item" onmousedown='startNativeExternalDrag(event,${JSON.stringify(ctxPaths)},${JSON.stringify(hid)})' onclick='hideCtx()'>⤢ Hold & Drag to External App</button>
      <button class="ctx-item" onclick='hideCtx();backupPathsToGDrive(${JSON.stringify(ctxPaths)},${JSON.stringify(hid)})'>Back Up to Google Drive</button>
      <button class="ctx-item" onclick='hideCtx();renamePrompt(${JSON.stringify(item)},${JSON.stringify(hid)})'>Rename (F2)</button>
      <button class="ctx-item" onclick='hideCtx();navigator.clipboard?.writeText(${JSON.stringify(item.path)});showToast("Path copied")'>Copy Path</button>
      ${hid===state.localHostId?`<button class="ctx-item" onclick='hideCtx();revealLocal(${JSON.stringify(item.path)})'>Show in Explorer</button>`:""}
      <button class="ctx-item danger" onclick='hideCtx();deletePaths(${JSON.stringify(ctxPaths)},false,${!!fromSplit},${JSON.stringify(hid)})'>♻ Move to Recycle Bin (Del)</button>
      <button class="ctx-item danger" onclick='hideCtx();deletePaths(${JSON.stringify(ctxPaths)},true,${!!fromSplit},${JSON.stringify(hid)})'>✕ Permanently Delete (Shift+Del)</button>
    `;
  }
  menu.classList.add("open");
  positionCtxMenu(menu, ev);
}
function hideCtx(){document.getElementById("ctxMenu").classList.remove("open")}
window.addEventListener("click", (e)=>{ if(!e.target.closest("#ctxMenu")) hideCtx(); if(!e.target.closest("#gridPopover") && !e.target.closest("button[onclick*='toggleGridPopover']")) toggleGridPopover(false); });

function toggleGridPopover(force){ const p=document.getElementById("gridPopover"); p.classList.toggle("open", force!==undefined ? force : !p.classList.contains("open")); }
function togglePane(){
  if((window.innerWidth || 1400) <= 920){
    state._narrowTreeOpen = !state._narrowTreeOpen;
    if(state._narrowTreeOpen) state._narrowInspOpen = false;
    applyResponsiveLayout();
    return;
  }
  state.treeCollapsed = !state.treeCollapsed;
  applyResponsiveLayout();
}
function toggleInspector(force){
  if((window.innerWidth || 1400) <= 1240){
    state._narrowInspOpen = force!==undefined ? !!force : !state._narrowInspOpen;
    if(state._narrowInspOpen) state._narrowTreeOpen = false;
    applyResponsiveLayout();
    return;
  }
  setPref("showInspector", force!==undefined ? force : !prefs.showInspector);
}
function goUp(){if(state.parentPath)loadFolder(state.parentPath)}
function toggleTreeFiles(){ prefs.showTreeFiles = !prefs.showTreeFiles; savePrefs(); if(state.currentPath) loadTree(state.currentPath); }
function toggleTreeSort(){
  const order = ["size", "date", "name"];
  state.treeSort = order[(order.indexOf(state.treeSort) + 1) % order.length];
  localStorage.setItem("dv_tree_sort", state.treeSort);
  syncTreeSortButton();
  if((state.treeChildren && state.treeChildren.length) || (state.files && state.files.length)){
    renderTree(state.activeHostId);
  }
  const tl=document.getElementById("treeList");
  if(tl) tl.scrollTop=0;
  if(state.currentPath) loadTree(state.currentPath);
}
async function rescanActive(){await hostApi(state.activeHostId,"/api/rescan",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"});showToast("Rescanning drives...");setTimeout(()=>selectHost(state.activeHostId,state.currentPath),800)}
function toggleViewMode(){setPref("viewMode", prefs.viewMode==="gallery"?"list":"gallery"); localStorage.setItem("dv_view", prefs.viewMode); resetBrowserScroll("browserArea");}
function changeSort(v){setPref("sort", v); localStorage.setItem("dv_sort", v); resetBrowserScroll("browserArea"); if(state.galleryMode)loadAllFilesGallery(false); else if(state.currentPath)loadFolder(state.currentPath)}
function syncRecursiveChip(){
  const chip=document.getElementById("recursiveChip");
  if(chip){
    chip.classList.toggle("active", !!state.recursive);
    chip.textContent="Include Subfolders: "+(state.recursive?"On":"Off");
  }
  const rc=document.getElementById("luToolRec");
  if(rc){
    rc.textContent=state.recursive?"On":"Off";
    rc.classList.toggle("active", !!state.recursive);
  }
}
function toggleRecursive(){
  state.recursive=!state.recursive;
  localStorage.setItem("dv_recursive", state.recursive ? "1" : "0");
  syncRecursiveChip();
  resetBrowserScroll("browserArea");
  if(state.currentPath) loadFolder(state.currentPath);
}
function _normFolderKey(p){ return String(p||"").replace(/[\\/]+$/,"").toLowerCase(); }
function _parentDirOf(p){ const s=String(p||"").replace(/[\\/]+$/,""); const i=Math.max(s.lastIndexOf("/"),s.lastIndexOf("\\")); return i>0?s.slice(0,i):""; }
function getEditsFoldersSet(){ try{ return new Set(JSON.parse(localStorage.getItem("dv_edits_folders")||"[]")); }catch{ return new Set(); } }
function isEditsFolderEnabled(dirPath){ const k=_normFolderKey(dirPath); return !!k && getEditsFoldersSet().has(k); }
function syncFolderEditsChip(){
  const on = isEditsFolderEnabled(state.currentPath);
  const chip = document.getElementById("editsFolderChip");
  if(chip){
    chip.classList.toggle("active", on);
    chip.textContent = "Edits Folder: " + (on ? "On" : "Off");
  }
  const chk = document.getElementById("editToEditsFolder");
  if(chk && state.activeFile){
    chk.checked = isEditsFolderEnabled(_parentDirOf(state.activeFile.path) || state.currentPath);
  }
}
function toggleFolderEditsRouting(forceVal){
  const targetDir = (document.getElementById("videoOverlay")?.classList.contains("open") && state.activeFile)
    ? (_parentDirOf(state.activeFile.path) || state.currentPath)
    : state.currentPath;
  const k = _normFolderKey(targetDir);
  if(!k) return;
  const s = getEditsFoldersSet();
  const next = forceVal !== undefined ? !!forceVal : !s.has(k);
  if(next) s.add(k); else s.delete(k);
  localStorage.setItem("dv_edits_folders", JSON.stringify(Array.from(s)));
  syncFolderEditsChip();
  showToast(next ? "Edits in this folder will save to Edits\\" : "Edits Folder routing turned off");
}
function onSearchInput(){clearTimeout(window._st);window._st=setTimeout(()=>{if(state.globalSearch)runGlobalSearch();else if(state.galleryMode)loadAllFilesGallery(false);else if(state.currentPath)loadFolder(state.currentPath)},280)}
function syncRailActive(mode="browse"){
  document.getElementById("railBrowse")?.classList.toggle("active", mode==="browse");
  document.getElementById("railGallery")?.classList.toggle("active", mode==="gallery");
  document.getElementById("railHogs")?.classList.toggle("active", mode==="hogs");
  document.getElementById("luNavBrowse")?.classList.toggle("active", mode==="browse");
  document.getElementById("luNavGallery")?.classList.toggle("active", mode==="gallery");
  document.getElementById("luNavHogs")?.classList.toggle("active", mode==="hogs");
  document.getElementById("railScanner")?.classList.toggle("active", mode==="scanner");
}
function showBrowseMode(){closeOverlay("allDrivesOverlay");closeOverlay("scannerOverlay");state.globalSearch=false;document.getElementById("globalSearchChip")?.classList.remove("active");if((state.spaceHogs||state.galleryMode)&&state.currentPath)loadFolder(state.currentPath);else syncRailActive("browse");}

function toggleGlobalSearchMode(){
  state.globalSearch = !state.globalSearch;
  const chip = document.getElementById("globalSearchChip");
  if(chip) chip.classList.toggle("active", state.globalSearch);
  if(state.globalSearch){
    runGlobalSearch();
  }else if(state.currentPath){
    loadFolder(state.currentPath);
  }
}
async function runGlobalSearch(){
  const q = document.getElementById("searchBox").value.trim();
  if(!q && state.filter==="all"){
    state.folders=[]; state.files=[];
    renderBreadcrumbs("", "All Drives Search — type a title, name, or keyword above");
    renderBrowser();
    return;
  }
  state.spaceHogs=false; state.galleryMode=false;
  syncRailActive("browse");
  const qs = new URLSearchParams({q, filter: state.filter==="large" ? "all" : (state.filter||"all"), limit:"150"});
  if(state.filter==="large") qs.set("minSizeMb", "100");
  try{
    const d = await hostApi(state.activeHostId, "/api/search/global?"+qs.toString(), {busyLabel:"Searching all drives..."});
    state.folders = (d.folders||[]).map(x=>({name:x.name, path:x.path, sizeBytes:x.sizeBytes, fileCount:x.fileCount, mediaCount:x.mediaCount}));
    state.files = d.files || [];
    renderBreadcrumbs("", `All Drives Search${q?` "${q}"`:""} (${state.folders.length} folders • ${state.files.length} files${d.truncated?"+":""})`);
    updateFooter(`${state.folders.length} folders • ${state.files.length} files across ${(d.rootsScanned||[]).length} roots`);
    renderBrowser();
    resetBrowserScroll("browserArea");
  }catch(e){ showToast("Global search failed: "+e.message); }
}

const _scannerExpanded = new Set();
const _scannerTreeCache = new Map();
async function openStorageScanner(){
  if(!state.activeHostId) return;
  syncRailActive("scanner");
  document.getElementById("scannerOverlay").classList.add("open");
  await renderScannerTree();
}
async function rescanScannerAll(){
  await hostApi(state.activeHostId,"/api/rescan",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"});
  _scannerTreeCache.clear();
  showToast("Deep rescanning all drives...");
  setTimeout(()=>renderScannerTree(), 900);
}
async function _loadScannerNodeData(path){
  try{
    const [treeRes, listRes] = await Promise.all([
      hostApi(state.activeHostId, "/api/tree?"+new URLSearchParams({path, sort:"size"}).toString(), {silent:true}).catch(()=>({children:[]})),
      hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path, sort:"size", order:"desc"}).toString(), {silent:true}).catch(()=>({files:[]}))
    ]);
    _scannerTreeCache.set(path, {
      children: treeRes.children || [],
      files: listRes.files || [],
      childLimit: 60,
      fileLimit: 60
    });
  }catch{
    _scannerTreeCache.set(path, {children:[], files:[], childLimit:60, fileLimit:60});
  }
}
async function toggleScannerNode(path){
  if(_scannerExpanded.has(path)){
    _scannerExpanded.delete(path);
    renderScannerTree();
    return;
  }
  _scannerExpanded.add(path);
  if(!_scannerTreeCache.has(path)){
    await _loadScannerNodeData(path);
  }
  renderScannerTree();
}
function showMoreScannerEntries(path, kind, addCount){
  const entry = _scannerTreeCache.get(path);
  if(!entry) return;
  if(kind === "folders") entry.childLimit = (entry.childLimit || 60) + Number(addCount || 60);
  else entry.fileLimit = (entry.fileLimit || 60) + Number(addCount || 60);
  renderScannerTree();
}
async function scannerDeleteItem(filePath, parentPath){
  const ok = await dvConfirm(`Move "${String(filePath).split(/[\\/]/).pop()}" to Recycle Bin / Trash?`, "Delete File", "Move to Recycle Bin", true);
  if(!ok) return;
  try{
    await hostApi(state.activeHostId, "/api/file/delete", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({paths:[filePath], permanent:false})
    });
    if(parentPath) await _loadScannerNodeData(parentPath);
    renderScannerTree();
    showToast("♻ Moved to Recycle Bin");
  }catch(e){ showToast("Delete failed: "+e.message); }
}
async function renderScannerTree(){
  const body = document.getElementById("scannerBody");
  const sum = document.getElementById("scannerSummary");
  if(!body) return;
  const prevScroll = body.scrollTop;
  const roots = state.drives || [];
  let totalCap=0, totalFree=0;
  roots.forEach(d=>{ totalCap+=(d.totalBytes||0); totalFree+=(d.freeBytes||0); });
  if(sum) sum.textContent = `${roots.length} drive(s) • ${fmt(totalFree)} free of ${fmt(totalCap)} total • Expand folders to inspect subfolders & individual files`;
  let html = "";
  const _fileBadge = (mt) => mt==="video" ? "🎬" : (mt==="image" ? "🖼" : (mt==="audio" ? "🎵" : "📄"));
  const renderNode = (item, depth, parentSize) => {
    const pad = 10 + depth * 20;
    const isExp = _scannerExpanded.has(item.path);
    const sz = Math.max(0, item.sizeBytes||0);
    const pct = parentSize > 0 ? Math.min(100, Math.round(sz * 100 / parentSize)) : 0;
    const jp = JSON.stringify(item.path);
    const jItem = JSON.stringify({name:item.name, path:item.path, isDir:true});
    html += `<div style="display:flex;align-items:center;gap:8px;padding:7px 10px;padding-left:${pad}px;background:${depth===0?"var(--card)":"var(--panel)"};border:1px solid var(--border);border-radius:10px">
      <button class="mini-btn" onclick='toggleScannerNode(${jp})' style="min-width:26px">${isExp?"▾":"▸"}</button>
      <div style="flex:1;min-width:0;cursor:pointer" onclick='closeOverlay("scannerOverlay");loadFolder(${jp})'>
        <div style="display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:700">
          <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${depth===0?"💾":"📁"} ${escHtml(item.name)}</span>
          <span style="color:var(--primary);flex-shrink:0">${item.sizeBytes>=0?fmt(item.sizeBytes):"Scanning..."} ${pct>0?`(${pct}%)`:""}</span>
        </div>
        <div class="bar" style="height:4px;margin-top:4px"><div style="width:${pct}%"></div></div>
      </div>
      <span style="font-size:11px;color:var(--muted);min-width:74px;text-align:right">${item.fileCount>=0?`${item.fileCount} files`:""}</span>
      <button class="mini-btn" onclick='closeOverlay("scannerOverlay");loadFolder(${jp})'>Open</button>
      <button class="mini-btn" onclick='closeOverlay("scannerOverlay");openFolderDuplicatesModal(${jp},state.activeHostId)' title="Find duplicates inside this folder">👯 Dupes</button>
      <button class="mini-btn" onclick='openTransferModal([${jItem}],true,state.activeHostId)' title="Move entire folder to another drive or device">Move Folder</button>
      <button class="mini-btn" onclick='openTransferModal([${jItem}],false,state.activeHostId)' title="Copy/Send entire folder to another drive or device">Send Folder</button>
    </div>`;
    if(isExp){
      const cached = _scannerTreeCache.get(item.path) || {children:[], files:[], childLimit:60, fileLimit:60};
      const children = Array.isArray(cached) ? cached : (cached.children || []);
      const files = Array.isArray(cached) ? [] : (cached.files || []);
      const childLimit = cached.childLimit || 60;
      const fileLimit = cached.fileLimit || 60;
      if(!children.length && !files.length){
        html += `<div style="padding:4px 10px 4px ${pad+34}px;font-size:11px;color:var(--muted)">Empty folder (no files or subfolders)</div>`;
      }else{
        children.slice(0, childLimit).forEach(ch => renderNode(ch, depth + 1, Math.max(1, sz)));
        if(children.length > childLimit){
          html += `<div style="padding:4px 10px 4px ${pad+34}px"><button class="mini-btn" onclick='showMoreScannerEntries(${jp},"folders",100)'>Show More Subfolders (${children.length - childLimit} left)</button></div>`;
        }
        const fPad = pad + 26;
        const shownFiles = files.slice(0, fileLimit);
        shownFiles.forEach(f=>{
          const fSz = Math.max(0, f.sizeBytes || 0);
          const fPct = sz > 0 ? Math.min(100, Math.round(fSz * 100 / sz)) : 0;
          const jf = JSON.stringify({name:f.name, path:f.path, sizeBytes:fSz, mediaType:f.mediaType||"other", extension:f.extension||"", modifiedMs:f.modifiedMs||0});
          const jfp = JSON.stringify(f.path);
          html += `<div oncontextmenu='showCtxMenu(event,${jf},state.activeHostId)' style="display:flex;align-items:center;gap:8px;padding:6px 10px;padding-left:${fPad}px;background:var(--bg);border:1px solid var(--border);border-radius:9px">
            <span style="font-size:14px;flex-shrink:0">${_fileBadge(f.mediaType)}</span>
            <div style="flex:1;min-width:0;cursor:pointer" onclick='closeOverlay("scannerOverlay");openFileViewer(${jf},false,state.activeHostId)'>
              <div style="display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:600">
                <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(f.name)}">${escHtml(f.name)}</span>
                <span style="color:var(--muted);flex-shrink:0">${fmt(fSz)}${fPct>0?` (${fPct}%)`:""}</span>
              </div>
              <div class="bar" style="height:3px;margin-top:3px"><div style="width:${fPct}%"></div></div>
            </div>
            <button class="mini-btn" onclick='closeOverlay("scannerOverlay");openFileViewer(${jf},false,state.activeHostId)'>Open</button>
            <button class="mini-btn" onclick='openTransferModal([${jf}],true,state.activeHostId)'>Move</button>
            <button class="mini-btn" style="color:var(--danger)" onclick='scannerDeleteItem(${jfp},${jp})'>♻</button>
          </div>`;
        });
        if(files.length > shownFiles.length){
          const rem = files.length - shownFiles.length;
          html += `<div style="padding:4px 10px 4px ${fPad}px;display:flex;gap:6px"><button class="mini-btn" onclick='showMoreScannerEntries(${jp},"files",100)'>Show 100 More Files (${rem} left)</button><button class="mini-btn" onclick='showMoreScannerEntries(${jp},"files",${files.length})'>Show All ${files.length} Files</button></div>`;
        }
      }
    }
  };
  for(const dr of roots){
    const used = Math.max(0, (dr.totalBytes||0) - (dr.freeBytes||0));
    renderNode({name:`${dr.name} (${fmt(dr.freeBytes)} free)`, path:dr.path, sizeBytes:used, fileCount:-1}, 0, Math.max(1, dr.totalBytes||used));
  }
  body.innerHTML = html || `<div style="padding:24px;text-align:center;color:var(--muted)">No drives detected</div>`;
  body.scrollTop = prevScroll;
}

state.orgGroups = [];
state.orgStrategy = "prefix";
async function openOrganizeModal(){
  if(!state.currentPath){ showToast("Open a folder first"); return; }
  document.getElementById("orgPathLbl").textContent = state.currentPath;
  document.getElementById("organizeModal").classList.add("open");
  await loadOrganizePreview(state.orgStrategy || "prefix");
}
async function loadOrganizePreview(strategy="prefix"){
  state.orgStrategy = strategy;
  document.getElementById("orgStratPrefix").classList.toggle("active", strategy==="prefix");
  document.getElementById("orgStratDate").classList.toggle("active", strategy==="date");
  document.getElementById("orgStratType").classList.toggle("active", strategy==="type");
  const body = document.getElementById("orgBody");
  const sum = document.getElementById("orgSummary");
  body.innerHTML = `<div style="padding:18px;color:var(--muted);text-align:center">Scanning filenames & metadata...</div>`;
  try{
    const res = await hostApi(state.activeHostId, "/api/organize/preview", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({path: state.currentPath, strategy})
    });
    state.orgGroups = (res.groups || []).map(g => ({...g, checked: true}));
    if(!state.orgGroups.length){
      body.innerHTML = `<div style="padding:20px;color:var(--muted);text-align:center">No multi-file groups found with this strategy. Try Month or Media Type.</div>`;
      sum.textContent = "0 groups";
      return;
    }
    body.innerHTML = state.orgGroups.map((g, idx)=>`
      <label style="display:flex;align-items:center;gap:10px;padding:8px 10px;background:var(--card);border:1px solid var(--border);border-radius:10px;cursor:pointer">
        <input type="checkbox" checked onchange="state.orgGroups[${idx}].checked=this.checked;updateOrgSummary()"/>
        <div style="flex:1;min-width:0">
          <div style="font-size:12px;font-weight:700">📁 ${escHtml(g.folderName)}/ <span style="color:var(--primary)">(${g.count} files • ${fmt(g.totalBytes)})</span></div>
          <div style="font-size:11px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${g.files.slice(0,4).map(f=>escHtml(f.name)).join(", ")}${g.files.length>4?" ...":""}</div>
        </div>
      </label>
    `).join("");
    updateOrgSummary();
  }catch(e){
    body.innerHTML = `<div style="padding:18px;color:var(--danger)">Preview failed: ${escHtml(e.message)}</div>`;
  }
}
function updateOrgSummary(){
  const sel = (state.orgGroups||[]).filter(g=>g.checked);
  const fCount = sel.reduce((a,g)=>a+g.count, 0);
  document.getElementById("orgSummary").textContent = `${sel.length} folder(s) • ${fCount} files will be organized`;
}
async function applyOrganizeGroups(){
  const sel = (state.orgGroups||[]).filter(g=>g.checked);
  if(!sel.length){ showToast("Select at least one group"); return; }
  const btn = document.getElementById("orgApplyBtn");
  if(btn){ btn.disabled=true; btn.textContent="Organizing..."; }
  try{
    const res = await hostApi(state.activeHostId, "/api/organize/apply", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({
        path: state.currentPath,
        groups: sel.map(g=>({folderName: g.folderName, paths: g.files.map(f=>f.path)}))
      })
    });
    showToast(`Organized ${res.movedCount||0} files into ${(res.foldersCreated||[]).length} folder(s)!`);
    closeDialog("organizeModal");
    await loadFolder(state.currentPath);
  }catch(e){ showToast("Organize failed: "+e.message); }
  finally{ if(btn){ btn.disabled=false; btn.textContent="Move Into Folders"; } }
}

state.gatherFolders = [];
state.gatherMode = "wizard";
state.gatherIdx = 0;
state.gatherSelectedPaths = new Set();
state.gatherFullView = localStorage.getItem("dv_gather_full") !== "0";
state.gatherCardPx = Math.max(140, Math.min(420, Number(localStorage.getItem("dv_gather_card_px")) || 240));
state.gatherSortBy = localStorage.getItem("dv_gather_sort") || "size:desc";
state.gatherFilterQuery = "";
state.gatherMergeKeywords = [];
state.gatherMergeSelected = new Set();
state.gatherMergeMatchPath = false;
state.gatherMergeTarget = "folders";
state.gatherMergeSelectedFiles = new Set();
state.gatherMergeFilePageLimit = 120;
state.gatherDupes = [];
state.gatherDupeSelected = new Set();
state.gatherDupeMatchBy = "exact";
state.gatherDupeScanning = false;
state._gatherThumbGen = 0;
state._gatherThumbObs = null;

function applyGatherFullView(){
  const modal = document.getElementById("gatherModal");
  const dlg = document.getElementById("gatherDialog");
  const dBody = document.getElementById("gatherDialogBody");
  const gBody = document.getElementById("gatherBody");
  const btn = document.getElementById("gatherFullViewBtn");
  const full = !!state.gatherFullView;
  if(modal) modal.style.padding = full ? "8px" : "18px";
  if(dlg){
    dlg.style.width = full ? "98vw" : "min(860px, 96vw)";
    dlg.style.maxWidth = full ? "98vw" : "860px";
    dlg.style.height = full ? "95vh" : "auto";
    dlg.style.maxHeight = full ? "95vh" : "88vh";
    dlg.style.borderRadius = full ? "16px" : "22px";
  }
  if(dBody){
    dBody.style.flex = full ? "1" : "";
    dBody.style.minHeight = full ? "0" : "";
    dBody.style.overflow = full ? "hidden" : "auto";
  }
  if(gBody){
    gBody.style.flex = full ? "1" : "";
    gBody.style.maxHeight = full ? "none" : "430px";
  }
  if(btn){
    btn.textContent = full ? "🗗 Compact" : "⛶ Full View";
    btn.classList.toggle("primary", full);
  }
}
function toggleGatherFullView(){
  state.gatherFullView = !state.gatherFullView;
  try{ localStorage.setItem("dv_gather_full", state.gatherFullView ? "1" : "0"); }catch{}
  applyGatherFullView();
}
function setGatherCardSize(val){
  const px = Math.max(140, Math.min(420, Number(val) || 240));
  state.gatherCardPx = px;
  try{ localStorage.setItem("dv_gather_card_px", String(px)); }catch{}
  const rng = document.getElementById("gatherCardSizeRange");
  const lbl = document.getElementById("gatherCardSizeLbl");
  if(rng && Number(rng.value) !== px) rng.value = String(px);
  if(lbl) lbl.textContent = `${px}px`;
  const grid = document.getElementById("gatherWizardGrid");
  if(grid) grid.style.gridTemplateColumns = `repeat(auto-fill, minmax(${px}px, 1fr))`;
}

function closeGatherModal(){
  state._gatherThumbGen = (state._gatherThumbGen || 0) + 1;
  if(state._gatherThumbObs){ try{ state._gatherThumbObs.disconnect(); }catch{} state._gatherThumbObs = null; }
  closeDialog("gatherModal");
}
async function openGatherModal(){
  if(!state.activeHostId){ showToast("Connect a device first"); return; }
  state.gatherCustomScanPath = "";
  const h = state.hosts.find(x=>x.hostId===state.activeHostId);
  const hName = h ? (h.label || h.name) : "This Device";
  document.getElementById("gatherSubLbl").textContent = `Device: ${hName} • Automatically skips folders with 0 videos & 0 pics`;
  refreshGatherDestSelect();
  applyGatherFullView();
  setGatherCardSize(state.gatherCardPx);
  if(!localStorage.getItem("dv_gather_sort") && prefs.sort){
    state.gatherSortBy = prefs.sort === "type:asc" ? "type:vid" : (prefs.sort === "type:desc" ? "type:pic" : prefs.sort);
  }
  const sortEl = document.getElementById("gatherSortSelect");
  if(sortEl) sortEl.value = state.gatherSortBy;
  const scopeSel = document.getElementById("gatherScopeSelect");
  if(scopeSel){
    const isIOS = state.activeHostOs === "ios" || (state.quickFolders || []).some(q => String(q.path || "") === "/Photos Library");
    if(state.currentPath === "mediastore://videos" || (isIOS && state.currentPath === "/Photos Library/Videos")) scopeSel.value = "mediastore_videos";
    else if(state.currentPath === "mediastore://all" || state.currentPath === "mediastore://images" || (isIOS && state.currentPath === "/Photos Library")) scopeSel.value = "mediastore";
  }
  const filEl = document.getElementById("gatherFileFilterInput");
  if(filEl) filEl.value = state.gatherFilterQuery || "";
  setGatherMode(state.gatherMode || "wizard", true);
  document.getElementById("gatherModal").classList.add("open");
  await scanGatherMediaFolders();
}
async function openFolderDuplicatesModal(folderPath="", hostOverride=""){
  const targetHost = hostOverride || state.activeHostId;
  if(!targetHost){ showToast("Connect a device first"); return; }
  if(hostOverride && hostOverride !== state.activeHostId){
    state.activeHostId = hostOverride;
  }
  const targetPath = folderPath || state.currentPath || "";
  if(!targetPath){ showToast("Open or right-click a folder first (or choose All Drives inside the scanner)"); }
  state.gatherCustomScanPath = targetPath;
  const h = state.hosts.find(x=>x.hostId===targetHost);
  const hName = h ? (h.label || h.name) : "This Device";
  document.getElementById("gatherSubLbl").textContent = targetPath
    ? `Device: ${hName} • Duplicate Scan Folder: ${targetPath}`
    : `Device: ${hName} • Duplicate Scan`;
  const scopeSel = document.getElementById("gatherScopeSelect");
  if(scopeSel && targetPath) scopeSel.value = "current";
  refreshGatherDestSelect();
  applyGatherFullView();
  setGatherCardSize(state.gatherCardPx);
  state.gatherDupes = [];
  setGatherMode("dupes", true);
  document.getElementById("gatherModal").classList.add("open");
  await scanGatherDuplicates();
}
function setGatherMode(mode, skipRender){
  state.gatherMode = ["checklist", "merge", "dupes"].includes(mode) ? mode : "wizard";
  const wizBtn = document.getElementById("gatherModeWizardBtn");
  const chkBtn = document.getElementById("gatherModeChecklistBtn");
  const mrgBtn = document.getElementById("gatherModeMergeBtn");
  const dupBtn = document.getElementById("gatherModeDupesBtn");
  const wizFoot = document.getElementById("gatherWizardFooter");
  const chkFoot = document.getElementById("gatherChecklistFooter");
  const mrgFoot = document.getElementById("gatherMergeFooter");
  const dupFoot = document.getElementById("gatherDupesFooter");
  const selAllBtn = document.getElementById("gatherSelAllBtn");
  const deselAllBtn = document.getElementById("gatherDeselAllBtn");
  const sizeWrap = document.getElementById("gatherCardSizeWrap");
  const sortEl = document.getElementById("gatherSortSelect");
  const filEl = document.getElementById("gatherFileFilterInput");
  const isWiz = state.gatherMode === "wizard";
  if(wizBtn) wizBtn.classList.toggle("primary", isWiz);
  if(chkBtn) chkBtn.classList.toggle("primary", state.gatherMode === "checklist");
  if(mrgBtn) mrgBtn.classList.toggle("primary", state.gatherMode === "merge");
  if(dupBtn) dupBtn.classList.toggle("primary", state.gatherMode === "dupes");
  if(wizFoot) wizFoot.style.display = isWiz ? "flex" : "none";
  if(chkFoot) chkFoot.style.display = state.gatherMode === "checklist" ? "flex" : "none";
  if(mrgFoot) mrgFoot.style.display = state.gatherMode === "merge" ? "flex" : "none";
  if(dupFoot) dupFoot.style.display = state.gatherMode === "dupes" ? "flex" : "none";
  if(sizeWrap) sizeWrap.style.display = isWiz ? "flex" : "none";
  if(sortEl) sortEl.style.display = isWiz ? "" : "none";
  if(filEl) filEl.style.display = isWiz ? "" : "none";
  if(selAllBtn){
    selAllBtn.style.display = state.gatherMode === "dupes" ? "none" : "";
    selAllBtn.textContent = isWiz ? "Select All Shown" : (state.gatherMode === "merge" ? "Select All Matching" : "Select All");
  }
  if(deselAllBtn){
    deselAllBtn.textContent = isWiz ? "Clear Folder" : (state.gatherMode === "dupes" ? "Clear Checked" : "Deselect All");
  }
  if(!skipRender){
    if(state.gatherMode === "dupes" && !state.gatherDupes.length && !state.gatherDupeScanning){
      scanGatherDuplicates();
    }else{
      renderGatherView();
    }
  }
}
function setGatherSort(val){
  state.gatherSortBy = val || "size:desc";
  try{ localStorage.setItem("dv_gather_sort", state.gatherSortBy); }catch{}
  if(state.gatherMode === "wizard") renderGatherWizard();
}
function setGatherFileFilter(val){
  state.gatherFilterQuery = String(val || "");
  state.gatherPageLimit = 120;
  if(state.gatherMode === "wizard") renderGatherWizard();
}
function onGatherScopeChange(){
  state.gatherCustomScanPath = "";
  if(state.gatherMode === "dupes") scanGatherDuplicates();
  else scanGatherMediaFolders();
}
function rescanCurrentGatherMode(){
  if(state.gatherMode === "dupes") scanGatherDuplicates();
  else scanGatherMediaFolders();
}
function refreshGatherDestSelect(){
  const sel = document.getElementById("gatherDestSelect");
  if(!sel) return;
  const zones = getDropZones().filter(z=>!z.hostId || z.hostId===state.activeHostId);
  if(!zones.length){
    sel.innerHTML = `<option value="">-- Click + New Drop Zone first --</option>`;
  }else{
    sel.innerHTML = zones.map(z=>`<option value="${escHtml(z.path)}">📁 ${escHtml(z.name)} (${escHtml(z.path)})</option>`).join("");
  }
}
async function createDropZoneFromGather(){
  await createAndPinDropZone();
  refreshGatherDestSelect();
  const sel = document.getElementById("gatherDestSelect");
  if(sel && sel.options.length) sel.selectedIndex = sel.options.length - 1;
}
function _getFolderMediaItems(f){
  if(!f) return [];
  if(Array.isArray(f.mediaItems) && f.mediaItems.length) return f.mediaItems;
  return (f.mediaPaths || []).map(p=>{
    const name = String(p).split(/[\\/]/).pop() || p;
    const ext = name.includes(".") ? name.split(".").pop().toLowerCase() : "";
    const isImg = ["jpg","jpeg","png","gif","webp","bmp","heic","avif"].includes(ext);
    return {name, path: p, sizeBytes: 0, mediaType: isImg ? "image" : "video"};
  });
}
function _normSlashKey(p){ return String(p||"").replace(/\\/g,"/").replace(/\/+$/,"").toLowerCase(); }
function _getActiveDropZoneKeys(){
  const keys = getDropZones()
    .filter(z => !z.hostId || z.hostId === state.activeHostId)
    .map(z => _normSlashKey(z.path))
    .filter(Boolean);
  const selDest = _normSlashKey(document.getElementById("gatherDestSelect")?.value || "");
  if(selDest && !keys.includes(selDest)) keys.push(selDest);
  return keys;
}
function _isInsideDropZone(p, zoneKeys){
  const k = _normSlashKey(p);
  if(!k) return false;
  return zoneKeys.some(zk => k === zk || k.startsWith(zk + "/"));
}
function onGatherDestChange(){
  const zoneKeys = _getActiveDropZoneKeys();
  const scope = document.getElementById("gatherScopeSelect")?.value || "all";
  if(scope === "mediastore" || scope === "mediastore_videos"){
    scanGatherMediaFolders();
    return;
  }
  const before = state.gatherFolders.length;
  state.gatherFolders = (state.gatherFolders || []).filter(f => !_isInsideDropZone(f.path, zoneKeys));
  if(state.gatherFolders.length !== before){
    state.gatherIdx = 0;
    state.gatherPageLimit = 120;
    renderGatherView();
  }
}
async function _walkRealMediaFoldersViaList(hostId, scanPath, zoneKeys, onProgress){
  const hasPhotosLib = (state.quickFolders || []).some(q => String(q.path || "") === "/Photos Library");
  const skipSegRe = /\/(\.thumbnails|\.deckvault_trash|Android\/data|Android\/obb)(\/|$)/i;
  const rawRoots = scanPath
    ? [scanPath]
    : [
        ...((state.drives || []).map(d=>d.path)),
        ...((state.quickFolders || []).map(q=>q.path))
      ];
  const seen = new Set();
  const q = [];
  rawRoots.forEach(p=>{
    const np = _normSlashKey(p);
    if(!p || String(p).startsWith("mediastore://") || String(p).startsWith("photos://")) return;
    if(hasPhotosLib && (String(p).startsWith("/Photos Library/Smart/") || p === "/Photos Library/Albums" || p === "/Photos Library/Videos")) return;
    if(skipSegRe.test(String(p).replace(/\\/g, "/")) || _isInsideDropZone(p, zoneKeys)) return;
    if(!seen.has(np)){ seen.add(np); q.push(p); }
  });
  const out = [];
  let totalItems = 0;
  const workers = Array.from({length: 4}, async ()=>{
    while(q.length){
      const p = q.shift();
      if(!p) continue;
      try{
        const d = await hostApi(hostId, "/api/list?"+new URLSearchParams({path:p, sort:"size", order:"desc"}).toString(), {silent:true});
        const media = (d.files||[]).filter(f => (f.mediaType==="video" || f.mediaType==="image") && !_isInsideDropZone(f.path, zoneKeys));
        if(media.length > 0){
          const vc = media.filter(f=>f.mediaType==="video").length;
          const ic = media.length - vc;
          const mb = media.reduce((a,f)=>a+(f.sizeBytes||0), 0);
          totalItems += media.length;
          out.push({
            name: d.name || p, path: d.path || p,
            videoCount: vc, imageCount: ic, mediaCount: media.length,
            mediaBytes: mb, samples: media.slice(0,3).map(f=>f.name),
            mediaPaths: media.map(f=>f.path),
            mediaItems: media.map(f=>({name:f.name, path:f.path, sizeBytes:f.sizeBytes||0, modifiedMs:f.modifiedMs||0, durationMs:f.meta?.durationMs||0, mediaType:f.mediaType}))
          });
          if(onProgress) onProgress(out.length, totalItems);
        }
        (d.folders||[]).forEach(sub=>{
          const sp = sub.path;
          if(!sp || String(sp).startsWith("mediastore://") || String(sp).startsWith("photos://")) return;
          if(skipSegRe.test(String(sp).replace(/\\/g, "/")) || _isInsideDropZone(sp, zoneKeys)) return;
          const sk = _normSlashKey(sp);
          if(!seen.has(sk)){ seen.add(sk); q.push(sp); }
        });
      }catch{}
    }
  });
  await Promise.all(workers);
  out.sort((a,b)=>b.mediaBytes - a.mediaBytes);
  return out;
}
async function scanGatherMediaFolders(){
  const body = document.getElementById("gatherBody");
  const scopeSel = document.getElementById("gatherScopeSelect");
  const hasMediaStore = (state.quickFolders || []).some(q => String(q.path || "").startsWith("mediastore://"));
  const hasIOSPhotos = state.activeHostOs === "ios" || (state.quickFolders || []).some(q => String(q.path || "") === "/Photos Library");
  const msOpt = document.getElementById("gatherScopeMediaStoreOpt");
  const msVidOpt = document.getElementById("gatherScopeMediaStoreVidOpt");
  if(msOpt){
    msOpt.style.display = (hasMediaStore || hasIOSPhotos) ? "" : "none";
    msOpt.textContent = (!hasMediaStore && hasIOSPhotos)
      ? "All iPhone Photos & Videos (Photos Library + Documents)"
      : "All Device Media (Full Device + MediaStore — Excludes Drop Zones)";
  }
  if(msVidOpt){
    msVidOpt.style.display = (hasMediaStore || hasIOSPhotos) ? "" : "none";
    msVidOpt.textContent = (!hasMediaStore && hasIOSPhotos)
      ? "All iPhone Videos (Photos Library + Documents)"
      : "All Device Videos (Full Device + MediaStore — Excludes Drop Zones)";
  }
  if(scopeSel && (scopeSel.value === "mediastore" || scopeSel.value === "mediastore_videos") && !hasMediaStore && !hasIOSPhotos) scopeSel.value = "all";
  const scope = scopeSel?.value || "all";
  const scanPath = scope === "current" ? (state.gatherCustomScanPath || state.currentPath || "") : "";
  const zoneKeys = _getActiveDropZoneKeys();
  const statusHtml = (msg)=>`<div id="gatherScanProg" style="padding:24px;text-align:center;color:var(--muted)">${msg}</div>`;
  body.innerHTML = statusHtml((scope==="mediastore"||scope==="mediastore_videos")
    ? (hasIOSPhotos && !hasMediaStore ? "Scanning iPhone Photos Library & Documents (excluding Drop Zones)..." : "Scanning all device folders + MediaStore (excluding Drop Zones)...")
    : "Scanning every folder &amp; subfolder for videos &amp; pics (skipping Drop Zones &amp; non-media folders)...");
  const setProg = (fc, ic)=>{ const el = document.getElementById("gatherScanProg"); if(el) el.textContent = `Scanning device... found ${fc} media folder(s) • ${ic} file(s) so far`; };
  state.gatherFolders = [];
  state.gatherIdx = 0;
  state.gatherPageLimit = 120;
  state.gatherSelectedPaths = new Set();
  updateGatherCountLbl();
  try{
    let list = [];
    if(scope === "mediastore" || scope === "mediastore_videos"){
      const onlyVideos = scope === "mediastore_videos";
      const [rawKey, rawOrd] = (state.gatherSortBy || prefs.sort || "date:desc").split(":");
      const apiSort = rawKey === "type" ? "type" : (["size","name","date","duration"].includes(rawKey) ? rawKey : "date");
      const apiOrder = rawOrd === "asc" ? "asc" : "desc";
      const realFoldersP = _walkRealMediaFoldersViaList(state.activeHostId, "", zoneKeys, setProg);
      let msPromises = [];
      if(hasMediaStore){
        msPromises = onlyVideos
          ? [hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path:"mediastore://videos", sort:apiSort, order:apiOrder}).toString(), {silent:true}).catch(()=>({files:[]}))]
          : [
              hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path:"mediastore://videos", sort:apiSort, order:apiOrder}).toString(), {silent:true}).catch(()=>({files:[]})),
              hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path:"mediastore://images", sort:apiSort, order:apiOrder}).toString(), {silent:true}).catch(()=>({files:[]})),
              hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path:"mediastore://all", sort:apiSort, order:apiOrder}).toString(), {silent:true}).catch(()=>({files:[]}))
            ];
      }else if(hasIOSPhotos){
        msPromises = [
          hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path: onlyVideos ? "/Photos Library/Videos" : "/Photos Library", sort:apiSort, order:apiOrder}).toString(), {silent:true}).catch(()=>({files:[]}))
        ];
      }
      const [realFolders, ...msResults] = await Promise.all([realFoldersP, ...msPromises]);
      const seenMs = new Set();
      const media = [];
      const pushFile = (f)=>{
        const mt = f.mediaType;
        if(onlyVideos ? (mt !== "video") : (mt !== "video" && mt !== "image")) return;
        if(_isInsideDropZone(f.path, zoneKeys)) return;
        const k = _normSlashKey(f.path);
        if(!k || seenMs.has(k)) return;
        seenMs.add(k);
        media.push({
          name: f.name,
          path: f.path,
          sizeBytes: f.sizeBytes || 0,
          modifiedMs: f.modifiedMs || 0,
          durationMs: f.durationMs || f.meta?.durationMs || 0,
          mediaType: mt
        });
      };
      // Prefer real filesystem items first (full disk paths & complete folder coverage), then merge any MediaStore/Photos-only items
      realFolders.forEach(rf => (rf.mediaItems || []).forEach(pushFile));
      msResults.forEach(res => (res.files || []).forEach(pushFile));
      if(media.length > 0){
        const vc = media.filter(f=>f.mediaType==="video").length;
        const ic = media.length - vc;
        const mb = media.reduce((a,f)=>a+(f.sizeBytes||0), 0);
        list.push({
          name: onlyVideos
            ? `All Device Videos — Full Scan (${vc} videos, Excludes Drop Zones)`
            : `All Device Media — Full Scan (${vc} vid, ${ic} pic, Excludes Drop Zones)`,
          path: onlyVideos ? (hasIOSPhotos && !hasMediaStore ? "/Photos Library/Videos" : "mediastore://videos") : (hasIOSPhotos && !hasMediaStore ? "/Photos Library" : "mediastore://all"),
          videoCount: vc, imageCount: ic, mediaCount: media.length,
          mediaBytes: mb, samples: media.slice(0,3).map(f=>f.name),
          mediaPaths: media.map(f=>f.path),
          mediaItems: media
        });
      }
    }else{
      try{
        const qs = new URLSearchParams({path: scanPath, minMedia: "1", limit: "0"});
        const res = await hostApi(state.activeHostId, "/api/scan/media-folders?"+qs.toString(), {silent:true});
        list = res.folders || [];
      }catch(_){
        list = await _walkRealMediaFoldersViaList(state.activeHostId, scanPath, zoneKeys, setProg);
      }
    }
    state.gatherFolders = list
      .filter(f => (scope === "mediastore" || scope === "mediastore_videos") || !_isInsideDropZone(f.path, zoneKeys))
      .map(f => ({...f, checked: false}));
    renderGatherView();
  }catch(e){
    body.innerHTML = `<div style="padding:20px;color:var(--danger)">Scan failed: ${escHtml(e.message)}</div>`;
  }
}
function _getVisibleWizardItems(f){
  const raw = _getFolderMediaItems(f).slice();
  const q = (state.gatherFilterQuery || "").trim().toLowerCase();
  const filtered = q ? raw.filter(it => String(it.name || "").toLowerCase().includes(q)) : raw;
  const sortVal = state.gatherSortBy || "size:desc";
  filtered.sort((a, b)=>{
    switch(sortVal){
      case "size:asc": return (a.sizeBytes || 0) - (b.sizeBytes || 0);
      case "size:desc": return (b.sizeBytes || 0) - (a.sizeBytes || 0);
      case "name:asc": return String(a.name || "").localeCompare(String(b.name || ""), undefined, {numeric:true, sensitivity:"base"});
      case "name:desc": return String(b.name || "").localeCompare(String(a.name || ""), undefined, {numeric:true, sensitivity:"base"});
      case "date:desc": return (b.modifiedMs || 0) - (a.modifiedMs || 0);
      case "date:asc": return (a.modifiedMs || 0) - (b.modifiedMs || 0);
      case "duration:desc": return (b.durationMs || 0) - (a.durationMs || 0) || ((b.sizeBytes || 0) - (a.sizeBytes || 0));
      case "type:vid": {
        const dt = (a.mediaType === "video" ? 0 : 1) - (b.mediaType === "video" ? 0 : 1);
        return dt || ((b.sizeBytes || 0) - (a.sizeBytes || 0));
      }
      case "type:pic": {
        const dt = (a.mediaType === "image" ? 0 : 1) - (b.mediaType === "image" ? 0 : 1);
        return dt || ((b.sizeBytes || 0) - (a.sizeBytes || 0));
      }
      default: return 0;
    }
  });
  return filtered;
}
function _initGatherThumbLoader(rootBody){
  const gen = (state._gatherThumbGen = (state._gatherThumbGen || 0) + 1);
  if(state._gatherThumbObs){ try{ state._gatherThumbObs.disconnect(); }catch{} state._gatherThumbObs = null; }
  if(!rootBody) return;
  const imgs = Array.from(rootBody.querySelectorAll("img[data-thumb-src]"));
  if(!imgs.length) return;
  const hObj = state.hosts.find(x => x.hostId === state.activeHostId);
  const isMobile = typeof isMobileHostObj === "function" ? isMobileHostObj(hObj) : false;
  const maxConc = isMobile ? 2 : 6;
  const q = [];
  const queued = new Set();
  let active = 0;

  const pump = ()=>{
    if(gen !== state._gatherThumbGen) return;
    while(active < maxConc && q.length){
      const img = q.shift();
      if(!img || !img.isConnected || img.dataset.thumbDone === "1") continue;
      active++;
      const src = img.dataset.thumbSrc;
      const done = ()=>{
        active = Math.max(0, active - 1);
        pump();
      };
      img.onload = ()=>{
        if(gen !== state._gatherThumbGen) return;
        img.dataset.thumbDone = "1";
        img.style.opacity = "1";
        done();
      };
      img.onerror = ()=>{
        if(gen !== state._gatherThumbGen) return;
        const r = Number(img.dataset.retry || 0);
        if(r < 2){
          img.dataset.retry = String(r + 1);
          setTimeout(()=>{
            if(gen !== state._gatherThumbGen || !img.isConnected) return;
            const sep = src.includes("?") ? "&" : "?";
            img.dataset.thumbSrc = src.replace(/([?&])_r=\d+_\d+/g, "") + sep + `_r=${r+1}_${Date.now()}`;
            q.push(img);
            pump();
          }, 600 * (r + 1));
        }else{
          img.dataset.thumbDone = "1";
        }
        done();
      };
      img.src = src;
    }
  };
  const enqueue = (img, front=false)=>{
    if(!img || queued.has(img) || img.dataset.thumbDone === "1") return;
    queued.add(img);
    if(front) q.unshift(img);
    else q.push(img);
    pump();
  };

  if("IntersectionObserver" in window){
    const obs = new IntersectionObserver((entries)=>{
      if(gen !== state._gatherThumbGen) return;
      const vis = [];
      entries.forEach(en=>{
        if(en.isIntersecting){
          obs.unobserve(en.target);
          vis.push(en.target);
        }
      });
      for(let i = vis.length - 1; i >= 0; i--) enqueue(vis[i], true);
    }, {root: rootBody, rootMargin: "260px"});
    state._gatherThumbObs = obs;
    imgs.forEach(im => obs.observe(im));
  }
  imgs.slice(0, 12).forEach(im => enqueue(im, false));
}
function renderGatherView(){
  if(state.gatherMode === "wizard") renderGatherWizard();
  else if(state.gatherMode === "checklist") renderGatherList();
  else if(state.gatherMode === "merge") renderGatherMerge();
  else if(state.gatherMode === "dupes") renderGatherDupes();
}
function renderGatherWizard(){
  const body = document.getElementById("gatherBody");
  const prevBtn = document.getElementById("gatherPrevBtn");
  const nextBtn = document.getElementById("gatherNextBtn");
  const skipBtn = document.getElementById("gatherSkipBtn");
  if(!state.gatherFolders.length){
    body.innerHTML = `<div style="padding:24px;text-align:center;color:var(--muted)">No folders with videos or pics found (all non-media folders were skipped).</div>`;
    if(prevBtn) prevBtn.disabled = true;
    if(nextBtn) nextBtn.disabled = true;
    if(skipBtn) skipBtn.disabled = true;
    updateGatherCountLbl();
    return;
  }
  if(state.gatherIdx < 0) state.gatherIdx = 0;
  if(state.gatherIdx >= state.gatherFolders.length) state.gatherIdx = state.gatherFolders.length - 1;
  const f = state.gatherFolders[state.gatherIdx];
  const allItems = _getFolderMediaItems(f);
  const items = _getVisibleWizardItems(f);
  const pageLimit = state.gatherPageLimit || 120;
  const visibleItems = items.slice(0, pageLimit);
  const inFolderSel = allItems.filter(it=>state.gatherSelectedPaths.has(it.path)).length;
  if(prevBtn) prevBtn.disabled = state.gatherIdx === 0;
  if(nextBtn) nextBtn.disabled = state.gatherIdx >= state.gatherFolders.length - 1;
  if(skipBtn) skipBtn.disabled = false;

  const cardPx = state.gatherCardPx || 240;
  const thumbW = Math.min(440, Math.max(220, Math.round(cardPx * 1.4)));
  const cardsHtml = visibleItems.map((it, idx)=>{
    const checked = state.gatherSelectedPaths.has(it.path);
    const thumbUrl = it.mediaType === "video"
      ? hostMediaUrl(state.activeHostId, "/api/video/thumbnail", {path: it.path, w: thumbW})
      : hostMediaUrl(state.activeHostId, "/api/image", {path: it.path, w: thumbW});
    return `
      <div id="gatherCard_${idx}" onclick="toggleGatherMediaItem(${idx})" oncontextmenu="showGatherCtxMenu(event, ${idx})" style="position:relative;border-radius:12px;overflow:hidden;border:2px solid ${checked?"var(--primary)":"var(--border)"};background:var(--card);cursor:pointer;display:flex;flex-direction:column">
        <div style="position:relative;aspect-ratio:16/10;background:#0a0a0c;overflow:hidden;display:flex;align-items:center;justify-content:center">
          <span style="font-size:26px;opacity:0.25;pointer-events:none">${it.mediaType==="video"?"🎬":"🖼"}</span>
          <img data-thumb-src="${thumbUrl}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;opacity:0;transition:opacity .16s"/>
          <span style="position:absolute;top:8px;left:8px;z-index:2;background:rgba(0,0,0,0.75);color:#fff;font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px">${it.mediaType==="video"?"🎬 VID":"🖼 PIC"}</span>
          <input type="checkbox" ${checked?"checked":""} onclick="event.stopPropagation();toggleGatherMediaItem(${idx})" style="position:absolute;top:8px;right:8px;z-index:2;width:20px;height:20px;accent-color:var(--primary);cursor:pointer"/>
          <button class="mini-btn" onclick="event.stopPropagation();openGatherPreview(${idx})" title="Watch / preview without leaving the wizard" style="position:absolute;bottom:8px;right:8px;z-index:2;background:rgba(0,0,0,0.78);color:#fff;border:1px solid rgba(255,255,255,0.22);padding:3px 8px;font-size:11px">👁 Preview</button>
        </div>
        <div style="padding:8px 10px;display:flex;flex-direction:column;gap:2px">
          <div style="font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(it.name)}">${escHtml(it.name)}</div>
          <div style="font-size:11px;color:var(--muted)">${it.sizeBytes?fmt(it.sizeBytes):""}</div>
        </div>
      </div>
    `;
  }).join("");

  const folderOpts = state.gatherFolders.map((gf, i)=>{
    const selMark = i === state.gatherIdx ? "selected" : "";
    const shortPath = String(gf.path || "").replace(/^[A-Za-z]:[\\/]/, "");
    return `<option value="${i}" ${selMark}>${i + 1}/${state.gatherFolders.length}: ${escHtml(gf.name)} (${gf.videoCount}v/${gf.imageCount}p • ${fmt(gf.mediaBytes)}) — ${escHtml(shortPath)}</option>`;
  }).join("");
  const remaining = Math.max(0, items.length - visibleItems.length);
  const filterNote = state.gatherFilterQuery?.trim() ? ` • Showing ${items.length} of ${allItems.length} matching "${escHtml(state.gatherFilterQuery.trim())}"` : "";

  body.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 12px;background:var(--card);border:1px solid var(--border);border-radius:10px;flex-wrap:wrap">
      <div style="min-width:0;flex:1;display:flex;flex-direction:column;gap:4px">
        <div style="font-size:13px;font-weight:800;display:flex;align-items:center;gap:8px;flex-wrap:wrap">
          <span style="color:var(--primary)">Folder ${state.gatherIdx + 1} of ${state.gatherFolders.length}</span>
          <select class="input" id="gatherFolderJumpSelect" onchange="jumpGatherFolder(this.value)" style="max-width:440px;padding:4px 8px;font-size:12px;font-weight:600">${folderOpts}</select>
          <span style="font-size:11px;color:var(--muted);font-weight:500">(${f.videoCount} vid • ${f.imageCount} pic • ${fmt(f.mediaBytes)}${filterNote})</span>
        </div>
        <div style="font-size:11px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(f.path)}">${escHtml(f.path)}</div>
      </div>
      <div style="font-size:12px;font-weight:700;color:var(--primary)">${inFolderSel} / ${allItems.length} checked here</div>
    </div>
    ${items.length ? `<div id="gatherWizardGrid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(${cardPx}px,1fr));gap:12px">${cardsHtml}</div>` : `<div style="padding:28px;text-align:center;color:var(--muted)">No files in this folder match "${escHtml(state.gatherFilterQuery)}"</div>`}
    ${remaining > 0 ? `
      <div style="display:flex;gap:8px;justify-content:center;align-items:center;padding:10px 0">
        <button class="pill-btn" onclick="showMoreGatherItems(120)">Show 120 More (${remaining} remaining)</button>
        <button class="pill-btn primary" onclick="showMoreGatherItems(${items.length})">Show All ${items.length} Items</button>
      </div>
    ` : ""}
  `;
  updateGatherCountLbl();
  _initGatherThumbLoader(body);
}
function showMoreGatherItems(add){
  const body = document.getElementById("gatherBody");
  const prevScroll = body ? body.scrollTop : 0;
  state.gatherPageLimit = (state.gatherPageLimit || 120) + Number(add || 120);
  renderGatherWizard();
  if(body) body.scrollTop = prevScroll;
}
function jumpGatherFolder(idx){
  const next = Number(idx);
  if(Number.isNaN(next) || next < 0 || next >= state.gatherFolders.length) return;
  state.gatherIdx = next;
  state.gatherPageLimit = 120;
  renderGatherWizard();
  const body = document.getElementById("gatherBody");
  if(body) body.scrollTop = 0;
}
function toggleGatherMediaItem(itemIdx){
  const body = document.getElementById("gatherBody");
  const prevScroll = body ? body.scrollTop : 0;
  const f = state.gatherFolders[state.gatherIdx];
  const items = state.gatherMode === "wizard" ? _getVisibleWizardItems(f) : _getFolderMediaItems(f);
  const it = items[itemIdx];
  if(!it) return;
  if(state.gatherSelectedPaths.has(it.path)) state.gatherSelectedPaths.delete(it.path);
  else state.gatherSelectedPaths.add(it.path);
  renderGatherWizard();
  if(body) body.scrollTop = prevScroll;
}
function gatherStep(delta){
  if(!state.gatherFolders.length) return;
  const next = state.gatherIdx + delta;
  if(next < 0 || next >= state.gatherFolders.length) return;
  state.gatherIdx = next;
  state.gatherPageLimit = 120;
  renderGatherWizard();
  const body = document.getElementById("gatherBody");
  if(body) body.scrollTop = 0;
}
function gatherSkipFolder(){
  if(!state.gatherFolders.length) return;
  const f = state.gatherFolders[state.gatherIdx];
  _getFolderMediaItems(f).forEach(it=>state.gatherSelectedPaths.delete(it.path));
  if(state.gatherIdx < state.gatherFolders.length - 1){
    state.gatherIdx += 1;
    state.gatherPageLimit = 120;
    renderGatherWizard();
    const body = document.getElementById("gatherBody");
    if(body) body.scrollTop = 0;
  }else{
    renderGatherWizard();
    showToast("Reached the last folder — click Move Selected Media when ready");
  }
}
function renderGatherList(){
  const body = document.getElementById("gatherBody");
  if(!state.gatherFolders.length){
    body.innerHTML = `<div style="padding:24px;text-align:center;color:var(--muted)">No folders with videos or pics found (all non-media folders were skipped).</div>`;
    updateGatherCountLbl();
    return;
  }
  body.innerHTML = state.gatherFolders.map((f, idx)=>`
    <label style="display:flex;align-items:flex-start;gap:10px;padding:8px 10px;background:var(--card);border:1px solid ${f.checked?"var(--primary)":"var(--border)"};border-radius:10px;cursor:pointer">
      <input type="checkbox" ${f.checked?"checked":""} onchange="state.gatherFolders[${idx}].checked=this.checked;updateGatherCountLbl()" style="margin-top:3px"/>
      <div style="flex:1;min-width:0">
        <div style="display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:700">
          <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">📁 ${escHtml(f.name)}</span>
          <span style="color:var(--primary);flex-shrink:0">${f.videoCount} vid • ${f.imageCount} pic • ${fmt(f.mediaBytes)}</span>
        </div>
        <div style="font-size:10px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${escHtml(f.path)}</div>
        ${f.samples?.length?`<div style="font-size:10px;color:var(--muted);margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${f.samples.map(s=>escHtml(s)).join(", ")}</div>`:""}
      </div>
    </label>
  `).join("");
  updateGatherCountLbl();
}

/* ---------- Folder & File Search & Merge Tab ---------- */
function setGatherMergeTarget(t){
  state.gatherMergeTarget = t === "files" ? "files" : "folders";
  state.gatherMergeFilePageLimit = 120;
  const btn = document.getElementById("gatherMergeExecBtn");
  if(btn) btn.textContent = state.gatherMergeTarget === "files" ? "Move Matching Files to Drop Zone" : "Merge & Move Matching Folders to Drop Zone";
  renderGatherMerge();
}
function _getMergeKeywords(liveInput=""){
  const out = [...(state.gatherMergeKeywords || [])];
  String(liveInput || "").split(",").forEach(part=>{
    const t = part.trim().toLowerCase();
    if(t && !out.includes(t)) out.push(t);
  });
  return out;
}
function _getMergeMatchingFolders(){
  const inputVal = document.getElementById("gatherMergeInput")?.value ?? state._gatherMergeDraft ?? "";
  const kws = _getMergeKeywords(inputVal);
  if(!kws.length) return [];
  const matchPath = !!state.gatherMergeMatchPath;
  return (state.gatherFolders || []).filter(f=>{
    const hay = matchPath ? String(f.path || "").toLowerCase() : String(f.name || "").toLowerCase();
    return kws.some(k => hay.includes(k));
  });
}
function _getMergeMatchingFiles(){
  const inputVal = document.getElementById("gatherMergeInput")?.value ?? state._gatherMergeDraft ?? "";
  const kws = _getMergeKeywords(inputVal);
  if(!kws.length) return [];
  const matchPath = !!state.gatherMergeMatchPath;
  const out = [];
  const seen = new Set();
  (state.gatherFolders || []).forEach(f=>{
    _getFolderMediaItems(f).forEach(it=>{
      const hay = matchPath ? String(it.path || "").toLowerCase() : String(it.name || "").toLowerCase();
      if(!kws.some(k => hay.includes(k))) return;
      const pk = _normSlashKey(it.path);
      if(seen.has(pk)) return;
      seen.add(pk);
      out.push({...it, folder: f.path || ""});
    });
  });
  return out;
}
function addGatherMergeKeyword(){
  const inp = document.getElementById("gatherMergeInput");
  if(!inp) return;
  const parts = String(inp.value || "").split(",").map(s=>s.trim().toLowerCase()).filter(Boolean);
  if(!parts.length) return;
  const set = new Set(state.gatherMergeKeywords || []);
  parts.forEach(p => set.add(p));
  state.gatherMergeKeywords = Array.from(set);
  state._gatherMergeDraft = "";
  renderGatherMerge();
}
function removeGatherMergeKeyword(idx){
  state.gatherMergeKeywords.splice(idx, 1);
  renderGatherMerge();
}
function onGatherMergeDraftInput(val){
  state._gatherMergeDraft = val;
  renderGatherMergeListOnly();
}
function toggleGatherMergeFolder(path, checked){
  if(checked) state.gatherMergeSelected.add(path);
  else state.gatherMergeSelected.delete(path);
  renderGatherMergeListOnly();
}
function toggleGatherMergeFile(idx){
  const files = _getMergeMatchingFiles();
  const it = files[idx];
  if(!it) return;
  if(state.gatherMergeSelectedFiles.has(it.path)) state.gatherMergeSelectedFiles.delete(it.path);
  else state.gatherMergeSelectedFiles.add(it.path);
  const body = document.getElementById("gatherBody");
  const prevScroll = body ? body.scrollTop : 0;
  renderGatherMergeListOnly();
  if(body) body.scrollTop = prevScroll;
}
function openMergeFilePreview(idx){
  const files = _getMergeMatchingFiles();
  const it = files[idx];
  if(!it) return;
  openGatherPreview({
    items: files,
    idx,
    folderName: it.folder || "Search Results",
    selMode: "merge"
  });
}
function showMergeFileCtxMenu(ev, idx){
  const files = _getMergeMatchingFiles();
  const it = files[idx];
  if(!it) return;
  showCtxMenu(ev, {name: it.name, path: it.path, sizeBytes: it.sizeBytes || 0, mediaType: it.mediaType}, state.activeHostId);
}
function renderGatherMerge(){
  const body = document.getElementById("gatherBody");
  const kws = state.gatherMergeKeywords || [];
  const isFiles = state.gatherMergeTarget === "files";
  const btn = document.getElementById("gatherMergeExecBtn");
  if(btn) btn.textContent = isFiles ? "Move Matching Files to Drop Zone" : "Merge & Move Matching Folders to Drop Zone";
  const chipsHtml = kws.map((k, idx)=>`
    <span class="chip active" style="display:inline-flex;align-items:center;gap:6px;padding:3px 9px;font-size:11px">
      ${escHtml(k)}
      <button onclick="removeGatherMergeKeyword(${idx})" style="background:none;border:0;color:inherit;cursor:pointer;font-weight:800;padding:0">✕</button>
    </span>
  `).join("");
  body.innerHTML = `
    <div style="display:flex;flex-direction:column;gap:8px;padding:10px 12px;background:var(--card);border:1px solid var(--border);border-radius:10px">
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
        <button class="pill-btn ${!isFiles?"primary":""}" onclick="setGatherMergeTarget('folders')" style="padding:5px 11px;font-size:12px">📁 Match Folders</button>
        <button class="pill-btn ${isFiles?"primary":""}" onclick="setGatherMergeTarget('files')" style="padding:5px 11px;font-size:12px">🎬 Match Files Across Folders</button>
        <input class="input" id="gatherMergeInput" value="${escHtml(state._gatherMergeDraft || "")}" oninput="onGatherMergeDraftInput(this.value)" onkeydown="if(event.key==='Enter'){event.preventDefault();addGatherMergeKeyword();}" placeholder="${isFiles?"Type filenames/keywords (comma-separated or Enter to add)...":"Type folder name(s) separated by commas or press Enter to add..."}" style="flex:1;min-width:220px;padding:6px 10px;font-size:12px"/>
        <button class="pill-btn primary" onclick="addGatherMergeKeyword()">+ Add Keyword</button>
        <label style="display:flex;align-items:center;gap:5px;font-size:11px;color:var(--muted);cursor:pointer">
          <input type="checkbox" ${state.gatherMergeMatchPath?"checked":""} onchange="state.gatherMergeMatchPath=this.checked;renderGatherMergeListOnly()" style="accent-color:var(--primary)"/>
          <span>Match full path too</span>
        </label>
      </div>
      ${kws.length ? `<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span style="font-size:11px;color:var(--muted)">Added Keywords:</span>${chipsHtml}<button class="mini-btn" onclick="state.gatherMergeKeywords=[];renderGatherMerge()">Clear Tags</button></div>` : `<div style="font-size:11px;color:var(--muted)">Tip: Switch between <b>Match Folders</b> and <b>Match Files Across Folders</b>, add one or more keywords (e.g. <b>tiktok</b>, <b>clips</b>), check results below, and move them all into your Drop Zone.</div>`}
    </div>
    <div id="gatherMergeResults" style="display:flex;flex-direction:column;gap:8px"></div>
  `;
  renderGatherMergeListOnly();
}
function renderGatherMergeListOnly(){
  const box = document.getElementById("gatherMergeResults");
  const body = document.getElementById("gatherBody");
  if(!box) return;
  const kws = _getMergeKeywords(document.getElementById("gatherMergeInput")?.value ?? state._gatherMergeDraft ?? "");
  const isFiles = state.gatherMergeTarget === "files";
  if(!kws.length){
    box.innerHTML = `<div style="padding:20px;text-align:center;color:var(--muted)">Enter one or more ${isFiles?"filename keywords":"folder names"} above to search across ${state.gatherFolders.length} scanned media folders.</div>`;
    updateGatherCountLbl();
    return;
  }
  if(isFiles){
    const matches = _getMergeMatchingFiles();
    if(!matches.length){
      box.innerHTML = `<div style="padding:20px;text-align:center;color:var(--muted)">No media files matched: ${kws.map(escHtml).join(", ")}</div>`;
      updateGatherCountLbl();
      return;
    }
    const pageLimit = state.gatherMergeFilePageLimit || 120;
    const shown = matches.slice(0, pageLimit);
    const remaining = Math.max(0, matches.length - shown.length);
    const cardPx = state.gatherCardPx || 220;
    const thumbW = Math.min(440, Math.max(220, Math.round(cardPx * 1.4)));
    const cardsHtml = shown.map((it, idx)=>{
      const checked = state.gatherMergeSelectedFiles.has(it.path);
      const thumbUrl = it.mediaType === "video"
        ? hostMediaUrl(state.activeHostId, "/api/video/thumbnail", {path: it.path, w: thumbW})
        : hostMediaUrl(state.activeHostId, "/api/image", {path: it.path, w: thumbW});
      return `
        <div onclick="toggleGatherMergeFile(${idx})" oncontextmenu="showMergeFileCtxMenu(event, ${idx})" style="position:relative;border-radius:12px;overflow:hidden;border:2px solid ${checked?"var(--primary)":"var(--border)"};background:var(--card);cursor:pointer;display:flex;flex-direction:column">
          <div style="position:relative;aspect-ratio:16/10;background:#0a0a0c;overflow:hidden;display:flex;align-items:center;justify-content:center">
            <span style="font-size:26px;opacity:0.25;pointer-events:none">${it.mediaType==="video"?"🎬":"🖼"}</span>
            <img data-thumb-src="${thumbUrl}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;opacity:0;transition:opacity .16s"/>
            <span style="position:absolute;top:8px;left:8px;z-index:2;background:rgba(0,0,0,0.75);color:#fff;font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px">${it.mediaType==="video"?"🎬 VID":"🖼 PIC"}</span>
            <input type="checkbox" ${checked?"checked":""} onclick="event.stopPropagation();toggleGatherMergeFile(${idx})" style="position:absolute;top:8px;right:8px;z-index:2;width:20px;height:20px;accent-color:var(--primary);cursor:pointer"/>
            <button class="mini-btn" onclick="event.stopPropagation();openMergeFilePreview(${idx})" style="position:absolute;bottom:8px;right:8px;z-index:2;background:rgba(0,0,0,0.78);color:#fff;border:1px solid rgba(255,255,255,0.22);padding:3px 8px;font-size:11px">👁 Preview</button>
          </div>
          <div style="padding:8px 10px;display:flex;flex-direction:column;gap:2px">
            <div style="font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(it.name)}">${escHtml(it.name)}</div>
            <div style="font-size:10px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(it.folder)}">${it.sizeBytes?fmt(it.sizeBytes)+" • ":""}${escHtml(it.folder)}</div>
          </div>
        </div>
      `;
    }).join("");
    box.innerHTML = `
      <div style="font-size:12px;color:var(--muted);padding:0 2px">${matches.length} matching media file(s) found across folders</div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(${cardPx}px,1fr));gap:12px">${cardsHtml}</div>
      ${remaining > 0 ? `<div style="display:flex;gap:8px;justify-content:center;padding:8px 0"><button class="pill-btn" onclick="state.gatherMergeFilePageLimit+=120;renderGatherMergeListOnly()">Show 120 More (${remaining} left)</button><button class="pill-btn primary" onclick="state.gatherMergeFilePageLimit=${matches.length};renderGatherMergeListOnly()">Show All ${matches.length}</button></div>` : ""}
    `;
    updateGatherCountLbl();
    _initGatherThumbLoader(body);
    return;
  }
  const matches = _getMergeMatchingFolders();
  if(!matches.length){
    box.innerHTML = `<div style="padding:20px;text-align:center;color:var(--muted)">No scanned media folders matched: ${kws.map(escHtml).join(", ")}</div>`;
    updateGatherCountLbl();
    return;
  }
  box.innerHTML = matches.map((f)=>{
    const checked = state.gatherMergeSelected.has(f.path);
    return `
      <label style="display:flex;align-items:flex-start;gap:10px;padding:8px 10px;background:var(--card);border:1px solid ${checked?"var(--primary)":"var(--border)"};border-radius:10px;cursor:pointer">
        <input type="checkbox" ${checked?"checked":""} onchange="toggleGatherMergeFolder(${escHtml(JSON.stringify(f.path))}, this.checked)" style="margin-top:3px;accent-color:var(--primary)"/>
        <div style="flex:1;min-width:0">
          <div style="display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:700">
            <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">📁 ${escHtml(f.name)}</span>
            <span style="color:var(--primary);flex-shrink:0">${f.videoCount} vid • ${f.imageCount} pic • ${fmt(f.mediaBytes)}</span>
          </div>
          <div style="font-size:10px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${escHtml(f.path)}</div>
        </div>
      </label>
    `;
  }).join("");
  updateGatherCountLbl();
}
async function executeGatherMerge(){
  const dest = document.getElementById("gatherDestSelect")?.value || "";
  if(!dest){ showToast("Create or select a Drop Zone first"); return; }
  const deleteOld = !!document.getElementById("gatherMergeDeleteOldChk")?.checked;
  const isFiles = state.gatherMergeTarget === "files";
  let paths = [];
  let folderPathsToCheck = [];
  let vidCount = 0, picCount = 0;

  if(isFiles){
    const selSet = state.gatherMergeSelectedFiles;
    const matched = _getMergeMatchingFiles().filter(it => selSet.has(it.path));
    if(!matched.length){ showToast("Check at least one matching file to move"); return; }
    paths = matched.map(it=>it.path);
    vidCount = matched.filter(it=>it.mediaType==="video").length;
    picCount = matched.length - vidCount;
    folderPathsToCheck = Array.from(new Set(matched.map(it=>it.folder).filter(Boolean)));
  }else{
    const selFolders = (state.gatherFolders || []).filter(f => state.gatherMergeSelected.has(f.path));
    if(!selFolders.length){ showToast("Check at least one matching folder to merge"); return; }
    paths = selFolders.flatMap(f => f.mediaPaths || _getFolderMediaItems(f).map(it=>it.path));
    if(!paths.length){ showToast("No media files found in checked folders"); return; }
    vidCount = selFolders.reduce((a,f)=>a+(f.videoCount||0), 0);
    picCount = selFolders.reduce((a,f)=>a+(f.imageCount||0), 0);
    folderPathsToCheck = selFolders.map(f=>f.path);
  }

  const btn = document.getElementById("gatherMergeExecBtn");
  if(btn){ btn.disabled = true; btn.textContent = "Moving..."; }
  try{
    const res = await hostApi(state.activeHostId, "/api/file/transfer", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({paths, destinationDir: dest, mode:"move", conflict:"rename"})
    });
    const moved = (res && typeof res.transferredCount === "number") ? res.transferredCount : paths.length;
    const errs = Array.isArray(res?.errors) ? res.errors : [];
    if(moved === 0 && errs.length > 0){
      showToast(`❌ Move failed: ${errs[0]}`, 6000);
      return;
    }
    let deletedFolders = 0;
    if(deleteOld && folderPathsToCheck.length){
      const sortedFps = folderPathsToCheck.slice().sort((a,b)=>b.length - a.length);
      for(const fp of sortedFps){
        try{
          const d = await hostApi(state.activeHostId, "/api/list?"+new URLSearchParams({path:fp}).toString(), {silent:true});
          if(!(d.files||[]).length && !(d.folders||[]).length){
            await hostApi(state.activeHostId, "/api/file/delete", {
              method:"POST", headers:{"Content-Type":"application/json"},
              body: JSON.stringify({paths:[fp], permanent:true})
            });
            deletedFolders++;
          }
        }catch{}
      }
    }
    if(isFiles) state.gatherMergeSelectedFiles.clear();
    else state.gatherMergeSelected.clear();
    const extraNote = (deleteOld && deletedFolders) ? ` • Deleted ${deletedFolders} empty folder(s)` : "";
    await _finishGatherMoveSuccess(dest, res, vidCount, picCount, paths.length, `${isFiles?"matching file(s)":"merged file(s)"}${extraNote}`);
  }catch(e){
    showToast("❌ Move failed: " + e.message, 6000);
  }finally{
    if(btn){
      btn.disabled = false;
      btn.textContent = state.gatherMergeTarget === "files" ? "Move Matching Files to Drop Zone" : "Merge & Move Matching Folders to Drop Zone";
    }
  }
}

/* ---------- Duplicate Scanner Tab ---------- */
async function scanGatherDuplicates(){
  const body = document.getElementById("gatherBody");
  const scope = document.getElementById("gatherScopeSelect")?.value || "all";
  const scanPath = scope === "current" ? (state.gatherCustomScanPath || state.currentPath || "") : "";
  const matchBy = state.gatherDupeMatchBy || "exact";
  state.gatherDupeScanning = true;
  state.gatherDupes = [];
  state.gatherDupeSelected = new Set();
  updateGatherCountLbl();
  if(body) body.innerHTML = `<div style="padding:28px;text-align:center;color:var(--muted)">🔍 Scanning for duplicate videos &amp; pics (${escHtml(matchBy)})... This may take a few seconds on large drives.</div>`;
  try{
    let groups = [];
    try{
      const qs = new URLSearchParams({path: scanPath, matchBy});
      const res = await hostApi(state.activeHostId, "/api/scan/duplicates?"+qs.toString(), {silent:true});
      groups = res.groups || [];
    }catch(_){
      if(!state.gatherFolders.length || scanPath) await scanGatherMediaFolders();
      const map = new Map();
      const scanKey = _normSlashKey(scanPath);
      (state.gatherFolders || []).forEach(f=>{
        if(scanKey && !_normSlashKey(f.path).startsWith(scanKey)) return;
        _getFolderMediaItems(f).forEach(it=>{
          const sz = it.sizeBytes || 0;
          const k = matchBy === "name" ? String(it.name||"").toLowerCase() : `${String(it.name||"").toLowerCase()}::${sz}`;
          if(!map.has(k)) map.set(k, []);
          map.get(k).push({
            name: it.name, path: it.path, folder: f.path,
            sizeBytes: sz, modifiedMs: it.modifiedMs || 0, mediaType: it.mediaType
          });
        });
      });
      map.forEach((items, k)=>{
        const uniq = [];
        const seenP = new Set();
        items.forEach(x=>{
          const pk = _normSlashKey(x.path);
          if(!seenP.has(pk)){ seenP.add(pk); uniq.push(x); }
        });
        if(uniq.length >= 2){
          uniq.sort((a,b)=>(b.sizeBytes - a.sizeBytes) || (a.modifiedMs - b.modifiedMs));
          const wasted = uniq.slice(1).reduce((a,x)=>a+(x.sizeBytes||0), 0);
          groups.push({
            id: k, matchType: matchBy === "name" ? "Same Name" : "Same Name + Size",
            sizeBytes: uniq[0].sizeBytes, wastedBytes: wasted, count: uniq.length,
            name: uniq[0].name, mediaType: uniq[0].mediaType, files: uniq
          });
        }
      });
      groups.sort((a,b)=>(b.wastedBytes - a.wastedBytes) || (b.count - a.count));
    }
    state.gatherDupes = groups;
    renderGatherDupes();
  }catch(e){
    if(body) body.innerHTML = `<div style="padding:20px;color:var(--danger)">Duplicate scan failed: ${escHtml(e.message)}</div>`;
  }finally{
    state.gatherDupeScanning = false;
  }
}
function toggleGatherDupeFile(path, checked){
  if(checked) state.gatherDupeSelected.add(path);
  else state.gatherDupeSelected.delete(path);
  renderGatherDupesListOnly();
}
function autoSelectDuplicates(strategy){
  const zoneKeys = _getActiveDropZoneKeys();
  state.gatherDupeSelected.clear();
  (state.gatherDupes || []).forEach(g=>{
    const files = (g.files || []).slice();
    if(files.length < 2) return;
    let keepIdx = 0;
    if(strategy === "keep_newest"){
      let bestT = -1;
      files.forEach((f, i)=>{ if((f.modifiedMs || 0) >= bestT){ bestT = f.modifiedMs || 0; keepIdx = i; } });
    }else{
      const dzIdx = files.findIndex(f => _isInsideDropZone(f.path, zoneKeys));
      if(dzIdx >= 0) keepIdx = dzIdx;
      else{
        let bestT = Infinity;
        files.forEach((f, i)=>{ const t = f.modifiedMs || Infinity; if(t < bestT){ bestT = t; keepIdx = i; } });
      }
    }
    files.forEach((f, i)=>{ if(i !== keepIdx) state.gatherDupeSelected.add(f.path); });
  });
  renderGatherDupesListOnly();
}
function openDupePreview(gIdx, fIdx){
  const g = state.gatherDupes?.[gIdx];
  const f = g?.files?.[fIdx];
  if(!f) return;
  openGatherPreview({
    items: g.files.map(x=>({name:x.name, path:x.path, sizeBytes:x.sizeBytes, mediaType:x.mediaType, folder:x.folder})),
    idx: fIdx,
    folderName: f.folder || g.name,
    isDupe: true
  });
}
function renderGatherDupes(){
  const body = document.getElementById("gatherBody");
  if(!body) return;
  const totalExtra = (state.gatherDupes || []).reduce((a,g)=>a+Math.max(0,(g.files||[]).length-1), 0);
  const totalWasted = (state.gatherDupes || []).reduce((a,g)=>a+(g.wastedBytes||0), 0);
  body.innerHTML = `
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between;padding:10px 12px;background:var(--card);border:1px solid var(--border);border-radius:10px">
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <span style="font-size:12px;font-weight:700">Match Rule:</span>
        <select class="input" onchange="state.gatherDupeMatchBy=this.value;scanGatherDuplicates()" style="padding:4px 8px;font-size:12px">
          <option value="exact" ${state.gatherDupeMatchBy==="exact"?"selected":""}>Exact Content (Byte Size + Hash)</option>
          <option value="name_size" ${state.gatherDupeMatchBy==="name_size"?"selected":""}>Same Filename + Exact Size</option>
          <option value="name" ${state.gatherDupeMatchBy==="name"?"selected":""}>Same Filename (Even if Re-encoded)</option>
        </select>
        <button class="pill-btn primary" onclick="scanGatherDuplicates()">🔍 Scan Now</button>
      </div>
      <div style="font-size:12px;font-weight:700;color:var(--primary)">${state.gatherDupes.length} group(s) • ${totalExtra} extra copies • ${fmt(totalWasted)} reclaimable</div>
    </div>
    <div id="gatherDupesList" style="display:flex;flex-direction:column;gap:8px"></div>
  `;
  renderGatherDupesListOnly();
}
function renderGatherDupesListOnly(){
  const listEl = document.getElementById("gatherDupesList");
  if(!listEl) return;
  const zoneKeys = _getActiveDropZoneKeys();
  const groups = state.gatherDupes || [];
  if(!groups.length){
    listEl.innerHTML = `<div style="padding:28px;text-align:center;color:var(--muted)">No duplicate videos or pics found in this scan!</div>`;
    updateGatherCountLbl();
    return;
  }
  const shown = groups.slice(0, 150);
  listEl.innerHTML = shown.map((g, gIdx)=>`
    <div style="background:var(--card);border:1px solid var(--border);border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:6px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
        <div style="font-size:12px;font-weight:800;display:flex;align-items:center;gap:8px">
          <span>${g.mediaType==="video"?"🎬":"🖼"} ${escHtml(g.name)}</span>
          <span class="mini-btn" style="pointer-events:none">${g.count} copies • ${fmt(g.sizeBytes)}</span>
        </div>
        <span style="font-size:11px;color:var(--primary);font-weight:700">${escHtml(g.matchType)} • ${fmt(g.wastedBytes)} extra</span>
      </div>
      <div style="display:flex;flex-direction:column;gap:4px">
        ${(g.files||[]).map((f, fIdx)=>{
          const checked = state.gatherDupeSelected.has(f.path);
          const inDz = _isInsideDropZone(f.path, zoneKeys);
          return `
            <div style="display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:8px;background:var(--panel);border:1px solid ${checked?"var(--primary)":"var(--border)"}">
              <input type="checkbox" ${checked?"checked":""} onchange="toggleGatherDupeFile(${escHtml(JSON.stringify(f.path))}, this.checked)" style="accent-color:var(--primary);cursor:pointer"/>
              <div style="flex:1;min-width:0">
                <div style="font-size:11px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${escHtml(f.path)}">${escHtml(f.path)}</div>
                <div style="font-size:10px;color:var(--muted)">${fmt(f.sizeBytes)}${f.modifiedMs?" • "+fmtDateTime(f.modifiedMs):""}${inDz?" • 📁 IN DROP ZONE":""}</div>
              </div>
              <button class="mini-btn" onclick="openDupePreview(${gIdx},${fIdx})">👁 Preview</button>
            </div>
          `;
        }).join("")}
      </div>
    </div>
  `).join("") + (groups.length > shown.length ? `<div style="text-align:center;color:var(--muted);font-size:11px;padding:6px">Showing top ${shown.length} of ${groups.length} duplicate groups (sorted by largest reclaimable size).</div>` : "");
  updateGatherCountLbl();
}
async function executeDuplicateAction(action){
  const paths = Array.from(state.gatherDupeSelected || []);
  if(!paths.length){ showToast("Check at least one duplicate copy first"); return; }
  if(action === "move"){
    const dest = document.getElementById("gatherDestSelect")?.value || "";
    if(!dest){ showToast("Create or select a Drop Zone first"); return; }
    const btn = document.getElementById("gatherDupeMoveBtn");
    if(btn){ btn.disabled = true; btn.textContent = "Moving..."; }
    try{
      const res = await hostApi(state.activeHostId, "/api/file/transfer", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body: JSON.stringify({paths, destinationDir: dest, mode:"move", conflict:"rename"})
      });
      state.gatherDupeSelected.clear();
      await _finishGatherMoveSuccess(dest, res, 0, 0, paths.length, "duplicate copy(s)");
    }catch(e){ showToast("❌ Move failed: " + e.message, 6000); }
    finally{ if(btn){ btn.disabled = false; btn.textContent = "Move Checked to Drop Zone"; } }
    return;
  }
  const ok = await dvConfirm(`Move ${paths.length} checked duplicate copy(s) to the Recycle Bin / Trash?`, "Remove Duplicates", "Move to Recycle Bin", true);
  if(!ok) return;
  const btn = document.getElementById("gatherDupeTrashBtn");
  if(btn){ btn.disabled = true; btn.textContent = "Removing..."; }
  try{
    const res = await hostApi(state.activeHostId, "/api/file/delete", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({paths, permanent: false})
    });
    const removedSet = new Set(paths);
    state.gatherDupes = state.gatherDupes
      .map(g => ({...g, files: (g.files||[]).filter(f => !removedSet.has(f.path))}))
      .filter(g => g.files.length >= 2)
      .map(g => ({...g, count: g.files.length, wastedBytes: (g.files[0]?.sizeBytes||0) * (g.files.length - 1)}));
    state.gatherDupeSelected.clear();
    renderGatherDupes();
    const cnt = res?.deletedCount ?? paths.length;
    const freed = res?.freedBytes ? ` (${fmt(res.freedBytes)} freed)` : "";
    showToast(`♻ Moved ${cnt} duplicate copy(s) to Recycle Bin${freed}`, 5500);
  }catch(e){ showToast("❌ Delete failed: " + e.message, 6000); }
  finally{ if(btn){ btn.disabled = false; btn.textContent = "♻ Move Checked Copies to Recycle Bin"; } }
}
function selectAllGather(val){
  if(state.gatherMode === "wizard"){
    const f = state.gatherFolders[state.gatherIdx];
    const items = _getVisibleWizardItems(f);
    items.forEach(it=>{
      if(val) state.gatherSelectedPaths.add(it.path);
      else state.gatherSelectedPaths.delete(it.path);
    });
    renderGatherWizard();
    return;
  }
  if(state.gatherMode === "merge"){
    if(state.gatherMergeTarget === "files"){
      const matches = _getMergeMatchingFiles();
      matches.forEach(it=>{
        if(val) state.gatherMergeSelectedFiles.add(it.path);
        else state.gatherMergeSelectedFiles.delete(it.path);
      });
    }else{
      const matches = _getMergeMatchingFolders();
      matches.forEach(f=>{
        if(val) state.gatherMergeSelected.add(f.path);
        else state.gatherMergeSelected.delete(f.path);
      });
    }
    renderGatherMergeListOnly();
    return;
  }
  if(state.gatherMode === "dupes"){
    if(!val){ state.gatherDupeSelected.clear(); renderGatherDupesListOnly(); }
    return;
  }
  state.gatherFolders.forEach(f=>f.checked=!!val);
  renderGatherList();
}
function updateGatherCountLbl(){
  const lbl = document.getElementById("gatherCountLbl");
  const moveSelBtn = document.getElementById("gatherMoveSelectedBtn");
  if(state.gatherMode === "wizard"){
    const cnt = state.gatherSelectedPaths.size;
    if(lbl) lbl.textContent = cnt ? `${cnt} media selected across folders` : `${state.gatherFolders.length} media folder(s) found`;
    if(moveSelBtn){
      moveSelBtn.textContent = cnt ? `Move ${cnt} Selected Media to Drop Zone` : "Move Selected Media to Drop Zone";
      moveSelBtn.disabled = cnt === 0;
    }
    return;
  }
  if(state.gatherMode === "merge"){
    if(state.gatherMergeTarget === "files"){
      const cnt = state.gatherMergeSelectedFiles.size;
      const tot = _getMergeMatchingFiles().length;
      if(lbl) lbl.textContent = cnt ? `${cnt} matching file(s) checked` : `${tot} matching file(s)`;
      return;
    }
    const sel = (state.gatherFolders || []).filter(f => state.gatherMergeSelected.has(f.path));
    const mc = sel.reduce((a,f)=>a+(f.mediaCount||0), 0);
    const mb = sel.reduce((a,f)=>a+(f.mediaBytes||0), 0);
    if(lbl) lbl.textContent = sel.length ? `${sel.length} matched folder(s) • ${mc} media (${fmt(mb)})` : `${_getMergeMatchingFolders().length} matching folder(s)`;
    return;
  }
  if(state.gatherMode === "dupes"){
    const cnt = state.gatherDupeSelected.size;
    if(lbl) lbl.textContent = cnt ? `${cnt} duplicate copy(s) checked` : `${state.gatherDupes.length} duplicate group(s)`;
    return;
  }
  const sel = state.gatherFolders.filter(f=>f.checked);
  const mc = sel.reduce((a,f)=>a+(f.mediaCount||0), 0);
  const mb = sel.reduce((a,f)=>a+(f.mediaBytes||0), 0);
  if(lbl) lbl.textContent = sel.length ? `${sel.length} folder(s) • ${mc} media (${fmt(mb)})` : `${state.gatherFolders.length} media folder(s) found`;
}
function showGatherCtxMenu(ev, itemIdx){
  const f = state.gatherFolders[state.gatherIdx];
  const items = _getVisibleWizardItems(f);
  const it = items[itemIdx];
  if(!it) return;
  showCtxMenu(ev, {name: it.name, path: it.path, sizeBytes: it.sizeBytes || 0, mediaType: it.mediaType}, state.activeHostId);
}
function openGatherPreviewInVlc(){
  const ctx = state._gatherPrevCtx;
  const it = ctx?.items?.[state.gatherPreviewIdx ?? 0];
  if(!it) return;
  openPathInExternalPlayer(it.path, state.activeHostId);
}
function _stopGatherPreviewMedia(){
  const stage = document.getElementById("gatherPrevStage");
  if(!stage) return;
  const v = stage.querySelector("video");
  if(v){ try{ v.pause(); v.removeAttribute("src"); v.load(); }catch{} }
  stage.innerHTML = "";
}
function openGatherPreview(itemIdxOrOpts){
  let items, idx, folderName, isDupe = false;
  if(typeof itemIdxOrOpts === "object" && itemIdxOrOpts !== null){
    items = itemIdxOrOpts.items || [];
    idx = itemIdxOrOpts.idx || 0;
    folderName = itemIdxOrOpts.folderName || "Duplicates";
    isDupe = !!itemIdxOrOpts.isDupe;
  }else{
    const f = state.gatherFolders[state.gatherIdx];
    items = _getVisibleWizardItems(f);
    idx = Number(itemIdxOrOpts) || 0;
    folderName = f?.name || "";
  }
  if(!items.length) return;
  state.gatherPreviewIdx = Math.max(0, Math.min(items.length - 1, idx));
  state._gatherPrevCtx = {items, folderName, isDupe};
  const it = items[state.gatherPreviewIdx];
  _stopGatherPreviewMedia();
  const titleEl = document.getElementById("gatherPrevTitle");
  const subEl = document.getElementById("gatherPrevSub");
  const pathEl = document.getElementById("gatherPrevPath");
  const stage = document.getElementById("gatherPrevStage");
  const prevBtn = document.getElementById("gatherPrevItemBtn");
  const nextBtn = document.getElementById("gatherNextItemBtn");
  const rawPath = String(it.path || "");
  const parentFolder = it.folder || _parentDirOf(rawPath) || folderName || "";
  if(titleEl) titleEl.textContent = it.name || "Preview";
  if(subEl) subEl.textContent = `${folderName} • Item ${state.gatherPreviewIdx + 1} of ${items.length}${it.sizeBytes ? " • " + fmt(it.sizeBytes) : ""}`;
  if(pathEl){
    pathEl.textContent = rawPath ? `📁 ${parentFolder ? parentFolder + "  —  " : ""}${rawPath}` : (parentFolder ? `📁 ${parentFolder}` : "");
    pathEl.title = rawPath || parentFolder;
  }
  if(prevBtn) prevBtn.disabled = state.gatherPreviewIdx === 0;
  if(nextBtn) nextBtn.disabled = state.gatherPreviewIdx >= items.length - 1;
  if(stage){
    if(it.mediaType === "video"){
      const hObj = state.hosts.find(x => x.hostId === state.activeHostId);
      const isMobile = typeof isMobileHostObj === "function" ? isMobileHostObj(hObj) : false;
      const extDot = ("." + (it.extension || (it.name || "").split(".").pop() || "")).toLowerCase();
      const startAsPlayable = !isMobile && (
        [".ts",".m2ts",".mts",".mkv",".avi",".wmv",".flv",".vob",".mpg",".mpeg"].includes(extDot)
        || needsLiveTranscode(it)
      );
      const directUrl = hostMediaUrl(state.activeHostId, "/api/stream", {path: it.path, v: Date.now()});
      const makePlayableUrl = (stSec=0) => hostMediaUrl(state.activeHostId, "/api/stream/playable", {
        path: it.path, start: Number(stSec || 0).toFixed(2), forceTranscode: "0", loop: "0", v: Date.now()
      });
      stage.innerHTML = `<div style="display:flex;flex-direction:column;gap:6px;width:100%">
        <video id="gatherPrevVid" ${startAsPlayable ? "" : "controls"} autoplay playsinline style="max-width:100%;max-height:62vh;width:100%;outline:none;background:#000;border-radius:8px"></video>
        <div id="gatherPrevBar" style="display:${startAsPlayable ? "flex" : "none"};align-items:center;gap:8px;padding:4px 8px;background:var(--panel);border:1px solid var(--border);border-radius:8px">
          <button type="button" class="mini-btn" id="gpPlayBtn">Pause</button>
          <button type="button" class="mini-btn" id="gpBackBtn">-5s</button>
          <button type="button" class="mini-btn" id="gpFwdBtn">+5s</button>
          <input type="range" id="gpSeekRange" min="0" max="1000" value="0" style="flex:1;accent-color:var(--primary);cursor:pointer"/>
          <span id="gpTimeTxt" style="font-size:11px;font-family:Consolas,monospace;white-space:nowrap">0:00 / ...</span>
        </div>
      </div>`;
      const v = document.getElementById("gatherPrevVid");
      if(v){
        v.src = startAsPlayable ? makePlayableUrl(0) : directUrl;
        let usingPlayable = startAsPlayable;
        let gpOffsetSec = 0;
        let gpDurSec = (it.meta?.durationMs || 0) / 1000.0;
        let gpDragging = false;
        const barEl = document.getElementById("gatherPrevBar");
        const playBtn = document.getElementById("gpPlayBtn");
        const rngEl = document.getElementById("gpSeekRange");
        const txtEl = document.getElementById("gpTimeTxt");
        const syncGpHud = () => {
          if(!usingPlayable || gpDragging || !rngEl || !txtEl) return;
          const cur = gpOffsetSec + (v.currentTime || 0);
          if(gpDurSec > 0.2){
            rngEl.value = String(Math.max(0, Math.min(1000, Math.round((cur / gpDurSec) * 1000))));
            txtEl.textContent = `${fmtDur(cur * 1000)} / ${fmtDur(gpDurSec * 1000)}`;
          }else{
            rngEl.value = "0";
            txtEl.textContent = `${fmtDur(cur * 1000)} / ...`;
          }
        };
        const seekGpTo = (targetSec) => {
          const clamped = gpDurSec > 0 ? Math.max(0, Math.min(gpDurSec, targetSec)) : Math.max(0, targetSec);
          gpOffsetSec = clamped;
          v.src = makePlayableUrl(clamped);
          v.play().catch(()=>{});
          syncGpHud();
        };
        const activatePlayableMode = () => {
          if(usingPlayable || isMobile) return;
          usingPlayable = true;
          v.controls = false;
          if(barEl) barEl.style.display = "flex";
          gpOffsetSec = 0;
          v.src = makePlayableUrl(0);
          v.play().catch(()=>{});
        };
        if(playBtn) playBtn.onclick = () => { if(v.paused) v.play().catch(()=>{}); else v.pause(); };
        document.getElementById("gpBackBtn")?.addEventListener("click", () => seekGpTo(gpOffsetSec + (v.currentTime || 0) - 5));
        document.getElementById("gpFwdBtn")?.addEventListener("click", () => seekGpTo(gpOffsetSec + (v.currentTime || 0) + 5));
        if(rngEl){
          rngEl.oninput = () => {
            gpDragging = true;
            if(gpDurSec > 0 && txtEl){
              const t = (Number(rngEl.value) / 1000) * gpDurSec;
              txtEl.textContent = `${fmtDur(t * 1000)} / ${fmtDur(gpDurSec * 1000)}`;
            }
          };
          rngEl.onchange = () => {
            gpDragging = false;
            if(gpDurSec > 0) seekGpTo((Number(rngEl.value) / 1000) * gpDurSec);
          };
        }
        v.onplay = () => { if(playBtn) playBtn.textContent = "Pause"; };
        v.onpause = () => { if(playBtn) playBtn.textContent = "Play"; };
        v.ontimeupdate = syncGpHud;
        v.onerror = () => { if(!usingPlayable) activatePlayableMode(); };
        v.onloadeddata = () => { if(!usingPlayable && v.videoWidth === 0) activatePlayableMode(); };
        if(gpDurSec <= 0.2 && it.path){
          hostApi(state.activeHostId, "/api/video/probe?" + new URLSearchParams({path: it.path}).toString(), {silent:true})
            .then(pr => {
              const dm = pr?.meta?.durationMs || 0;
              if(dm > 0){
                it.meta = Object.assign({}, it.meta || {}, pr.meta);
                gpDurSec = dm / 1000.0;
                syncGpHud();
              }
            }).catch(()=>{});
        }else{
          syncGpHud();
        }
        v.play().catch(()=>{});
      }
    }else{
      const imgUrl = hostMediaUrl(state.activeHostId, "/api/image", {path: it.path, v: Date.now()});
      stage.innerHTML = `<img src="${imgUrl}" style="max-width:100%;max-height:66vh;object-fit:contain;display:block"/>`;
    }
  }
  syncGatherPreviewCheckBtn();
  document.getElementById("gatherPreviewModal")?.classList.add("open");
}
function syncGatherPreviewCheckBtn(){
  const ctx = state._gatherPrevCtx;
  const it = ctx?.items?.[state.gatherPreviewIdx ?? 0];
  const btn = document.getElementById("gatherPrevCheckBtn");
  if(!btn || !it) return;
  const isDupe = !!ctx.isDupe || ctx.selMode === "dupes";
  const isMerge = ctx.selMode === "merge";
  const selSet = isDupe ? state.gatherDupeSelected : (isMerge ? state.gatherMergeSelectedFiles : state.gatherSelectedPaths);
  const checked = selSet.has(it.path);
  btn.textContent = checked ? (isDupe ? "✓ Checked (Click to Uncheck)" : "✓ Checked for Move (Click to Uncheck)") : (isDupe ? "☐ Check Duplicate" : "☐ Check for Move");
  btn.classList.toggle("primary", checked);
}
function toggleGatherPreviewCheck(){
  const ctx = state._gatherPrevCtx;
  const it = ctx?.items?.[state.gatherPreviewIdx ?? 0];
  if(!it) return;
  if(ctx.isDupe || ctx.selMode === "dupes"){
    toggleGatherDupeFile(it.path, !state.gatherDupeSelected.has(it.path));
  }else if(ctx.selMode === "merge"){
    toggleGatherMergeFile(state.gatherPreviewIdx ?? 0);
  }else{
    const idx = state.gatherPreviewIdx ?? 0;
    toggleGatherMediaItem(idx);
  }
  syncGatherPreviewCheckBtn();
}
function stepGatherPreview(delta){
  const ctx = state._gatherPrevCtx;
  const items = ctx?.items || [];
  const next = (state.gatherPreviewIdx ?? 0) + delta;
  if(next < 0 || next >= items.length) return;
  openGatherPreview({...ctx, idx: next});
}
function closeGatherPreview(){
  _stopGatherPreviewMedia();
  document.getElementById("gatherPreviewModal")?.classList.remove("open");
}

async function _finishGatherMoveSuccess(dest, res, vidCount, picCount, fallbackCount, label){
  const moved = (res && typeof res.transferredCount === "number") ? res.transferredCount : fallbackCount;
  const movedBytes = (res && typeof res.transferredBytes === "number") ? res.transferredBytes : 0;
  const errs = Array.isArray(res?.errors) ? res.errors : [];
  if(moved === 0 && errs.length > 0){
    showToast(`❌ Move failed: ${errs[0]}`, 6000);
    return false;
  }
  closeGatherPreview();
  closeGatherModal();
  await loadFolder(dest);
  const newFileCount = (state.files || []).length;
  const destName = String(dest).split(/[\\/]/).filter(Boolean).pop() || dest;
  const parts = [];
  if(vidCount) parts.push(`${vidCount} vid`);
  if(picCount) parts.push(`${picCount} pic`);
  const detail = parts.length ? parts.join(", ") : label;
  const sizePart = movedBytes ? ` • ${fmt(movedBytes)}` : "";
  const errPart = errs.length ? ` (${errs.length} failed)` : "";
  showToast(`✅ Moved ${moved} ${label} (${detail}${sizePart}) to "${destName}" — ${newFileCount} file(s) now in folder${errPart}`, 6500);
  return true;
}

async function executeGatherSelectedFiles(){
  const dest = document.getElementById("gatherDestSelect")?.value || "";
  if(!dest){ showToast("Create or select a Drop Zone first"); return; }
  const paths = Array.from(state.gatherSelectedPaths);
  if(!paths.length){ showToast("Check at least one video or pic first"); return; }
  let vidCount = 0, picCount = 0;
  const selSet = new Set(paths);
  state.gatherFolders.forEach(f=>{
    _getFolderMediaItems(f).forEach(it=>{
      if(selSet.has(it.path)){
        if(it.mediaType === "video") vidCount++;
        else picCount++;
      }
    });
  });
  const btn = document.getElementById("gatherMoveSelectedBtn");
  if(btn){ btn.disabled=true; btn.textContent="Moving..."; }
  try{
    const res = await hostApi(state.activeHostId, "/api/file/transfer", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({paths, destinationDir: dest, mode:"move", conflict:"rename"})
    });
    const ok = await _finishGatherMoveSuccess(dest, res, vidCount, picCount, paths.length, "file(s)");
    if(ok) state.gatherSelectedPaths.clear();
  }catch(e){ showToast("❌ Move failed: "+e.message, 6000); }
  finally{
    if(btn){ btn.disabled=false; updateGatherCountLbl(); }
  }
}
async function executeGatherMove(mode="files"){
  const dest = document.getElementById("gatherDestSelect")?.value || "";
  if(!dest){ showToast("Create or select a Drop Zone first"); return; }
  const sel = state.gatherFolders.filter(f=>f.checked);
  if(!sel.length){ showToast("Check at least one folder to move"); return; }
  const paths = mode === "folders"
    ? sel.map(f=>f.path)
    : sel.flatMap(f=>f.mediaPaths || []);
  if(!paths.length){ showToast("No files found in selected folders"); return; }
  const vidCount = mode === "folders" ? 0 : sel.reduce((a,f)=>a+(f.videoCount||0), 0);
  const picCount = mode === "folders" ? 0 : sel.reduce((a,f)=>a+(f.imageCount||0), 0);
  const btn = document.getElementById(mode==="folders"?"gatherMoveFoldersBtn":"gatherMoveFilesBtn");
  if(btn){ btn.disabled=true; btn.textContent="Moving..."; }
  try{
    const res = await hostApi(state.activeHostId, "/api/file/transfer", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({paths, destinationDir: dest, mode:"move", conflict:"rename"})
    });
    await _finishGatherMoveSuccess(dest, res, vidCount, picCount, paths.length, mode==="folders"?"folder(s)":"file(s)");
  }catch(e){ showToast("❌ Move failed: "+e.message, 6000); }
  finally{
    if(btn){
      btn.disabled=false;
      btn.textContent = mode==="folders" ? "Move Checked Folders" : "Move All Videos & Pics Together";
    }
  }
}
async function createFolderHere(){if(!state.currentPath)return;const n=await dvPrompt("Create New Folder","","Create");if(!n)return;await hostApi(state.activeHostId,"/api/folder/create",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({parentDir:state.currentPath,name:n})});await loadFolder(state.currentPath);}

function toggleSelectMode(){
  state.selectMode = !state.selectMode;
  const btn = document.getElementById("selectModeBtn");
  if(btn){ btn.classList.toggle("primary", state.selectMode); btn.textContent = state.selectMode ? "☑ Selecting" : "☑ Select"; }
  renderBrowser();
}
function handleSelectClick(idx, path, shift){
  if(shift && state.lastSelectedIdx>=0 && state.files.length){
    const a=Math.min(state.lastSelectedIdx, idx), b=Math.max(state.lastSelectedIdx, idx);
    for(let i=a;i<=b;i++) state.selected.add(state.files[i].path);
  }else{
    if(state.selected.has(path)) state.selected.delete(path);
    else state.selected.add(path);
    state.lastSelectedIdx = idx;
  }
  updateSelBar(); renderBrowser();
}
function toggleSelect(path){if(state.selected.has(path))state.selected.delete(path);else state.selected.add(path);updateSelBar();renderBrowser()}
function selectAllFiles(){state.files.forEach(f=>state.selected.add(f.path));updateSelBar();renderBrowser()}
function invertSelection(){ const next=new Set(); state.files.forEach(f=>{ if(!state.selected.has(f.path)) next.add(f.path); }); state.selected=next; updateSelBar(); renderBrowser(); }
function clearSelection(){state.selected.clear();state.lastSelectedIdx=-1;updateSelBar();renderBrowser()}
function getSelectedFiles(){return state.files.filter(f=>state.selected.has(f.path))}
function updateSelBar(){
  const bar=document.getElementById("selBar");
  document.body.classList.toggle("has-selection", state.selected.size>0);
  if(state.selected.size>0){
    bar.classList.add("open");
    const selFiles = getSelectedFiles();
    const selBytes = selFiles.reduce((a,f)=>a+(f.sizeBytes||0), 0);
    document.getElementById("selCount").textContent = `${state.selected.size} selected • ${fmt(selBytes)}`;
    const vidCnt = selFiles.filter(f=>f.mediaType==="video").length;
    const mBtn = document.getElementById("mergeSelBtn");
    if(mBtn){
      mBtn.style.display = vidCnt >= 2 ? "inline-flex" : "none";
      mBtn.textContent = `🎞 Merge ${vidCnt} Videos`;
    }
  }
  else bar.classList.remove("open");
}

async function loadSpaceHogs(){
  if(!state.currentPath)return;
  state.spaceHogs=true;
  state.galleryMode=false;
  syncRailActive("hogs");
  const d=await hostApi(state.activeHostId,"/api/largest?"+new URLSearchParams({path:state.currentPath,filter:"video",limit:"80"}).toString());
  state.folders=[]; state.files=d.files||[];
  renderBreadcrumbs(state.currentPath, `Largest Space Hogs (${state.files.length})`);
  renderBrowser();
  resetBrowserScroll("browserArea");
}
async function loadAllFilesGallery(resetSort=true){
  if(!state.activeHostId) return;
  closeOverlay("allDrivesOverlay");
  if(resetSort){
    prefs.sort = "date:desc";
    prefs.viewMode = "gallery";
    savePrefs();
    localStorage.setItem("dv_sort", prefs.sort);
    localStorage.setItem("dv_view", prefs.viewMode);
    applyVisualPrefs();
  }
  state.galleryMode = true;
  state.spaceHogs = false;
  state.browserRenderLimit = 180;
  syncRailActive("gallery");
  clearSelection();
  const [sortBy, order] = (prefs.sort || "date:desc").split(":");
  const q = document.getElementById("searchBox").value.trim();
  const qs = new URLSearchParams({sort: sortBy || "date", order: order || "desc", filter: state.filter || "all", limit: "1500"});
  if(q) qs.set("q", q);
  let d = null;
  try{
    d = await hostApi(state.activeHostId, "/api/gallery?" + qs.toString(), {busyLabel: "Loading All Files Gallery..."});
  }catch(err){
    const fallbackPath = state.drives[0]?.path || state.currentPath;
    if(!fallbackPath) throw err;
    const fqs = new URLSearchParams({path: fallbackPath, sort: sortBy || "date", order: order || "desc", filter: state.filter || "all", recursive: "1"});
    if(q) fqs.set("q", q);
    d = await hostApi(state.activeHostId, "/api/list?" + fqs.toString(), {busyLabel: "Loading All Files Gallery..."});
  }
  state.folders = [];
  state.files = d.files || [];
  renderBreadcrumbs(state.currentPath || "", `All Files Gallery (${state.files.length})`);
  updateFooter(`All Files Gallery • ${state.files.length} files • ${fmt(d.totalSizeBytes || 0)}`);
  renderBrowser();
  resetBrowserScroll("browserArea");
}

/* All Devices, Cloud & Drives Dashboard */
async function openAllDrives(){document.getElementById("allDrivesOverlay").classList.add("open");await refreshAllDrives()}
async function refreshAllDrives(){
  const body=document.getElementById("allDrivesBody");
  body.innerHTML=`<div style="padding:24px;color:var(--muted)">Querying all paired devices & cloud drives...</div>`;
  try{ const cl=await sysFetch("/api/cloud/list"); state.cloudProviders=cl.cloudProviders||[]; renderCloudSection(); }catch{}
  const snaps = await Promise.all(state.hosts.map(async h=>{
    try{const r=await hostApi(h.hostId,"/api/roots");return{host:h,online:true,os:r.os||h.os,drives:r.drives||[],quick:r.quickFolders||[]}}
    catch(e){return{host:h,online:false,os:h.os,drives:[],quick:[],err:e.message}}
  }));
  const allDrives = snaps.flatMap(s=>s.drives);
  const totalCap = allDrives.reduce((a,d)=>a+(d.totalBytes||0),0), totalFree = allDrives.reduce((a,d)=>a+(d.freeBytes||0),0);
  document.getElementById("allDrivesSummary").textContent=`${snaps.filter(s=>s.online).length}/${snaps.length} devices online • ${state.cloudProviders.length} cloud mount(s) • ${allDrives.length} drives • ${fmt(totalFree)} free of ${fmt(totalCap)}`;
  body.innerHTML="";
  if(isLumenStyle(prefs.surfaceStyle)){
    const hero=document.createElement("div"); hero.className="lumen-hero";
    const onlineCount = snaps.filter(s=>s.online).length;
    hero.innerHTML=`<div class="lumen-hero-art"></div><div class="lumen-hero-inner">
      <div class="lumen-hero-eyebrow">Connected Storage · ${onlineCount}/${snaps.length} Devices Online</div>
      <div class="lumen-hero-title">${fmt(totalFree)} Free</div>
      <div class="lumen-hero-sub">${allDrives.length} drive(s) · ${state.cloudProviders.length} cloud mount(s) · ${fmt(totalCap)} total capacity</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">
        <button class="pill-btn primary" onclick="closeOverlay('allDrivesOverlay')">Browse Files</button>
        <button class="pill-btn" onclick="refreshAllDrives()">Rescan Fleet</button>
        <button class="pill-btn" onclick="cycleQuickStyle()">Switch Style (${SURFACE_STYLES[prefs.surfaceStyle]?.label || "Lumen"})</button>
      </div>
    </div>`;
    body.appendChild(hero);
  }
  if(state.cloudProviders.length){
    const cc=document.createElement("div"); cc.className="section-card";
    cc.innerHTML=`<div style="display:flex;align-items:center;justify-content:space-between"><strong style="font-size:15px">Cloud & Storage Apps</strong><button class="mini-btn" onclick="openCloudModal()">Manage / Connect Apps</button></div><div class="drives-grid">${state.cloudProviders.map(c=>`<div class="drive-card" onclick='jumpToDrive(${JSON.stringify(state.localHostId)},${JSON.stringify(c.path)})' oncontextmenu='showTargetCtxMenu(event,${JSON.stringify(state.localHostId)},${JSON.stringify(c.path)},${JSON.stringify(c.name)},"cloud",${JSON.stringify(c.id)})'><div style="display:flex;justify-content:space-between;font-weight:700;font-size:13px"><span>☁ ${c.name}</span><span style="color:var(--primary)">${c.freeBytes>0?fmt(c.freeBytes)+" free":"Cloud"}</span></div><div style="font-size:11px;color:var(--muted);word-break:break-all">${c.path}</div><div style="font-size:10px;color:var(--muted)">Left-click Open • Right-click Split View</div></div>`).join("")}</div>`;
    body.appendChild(cc);
  }
  snaps.forEach(s=>{
    const card=document.createElement("div"); card.className="section-card";
    const status = s.online ? `<span style="color:var(--success)">● Online</span>` : `<span style="color:var(--danger)">● Offline</span>`;
    let html=`<div style="display:flex;align-items:center;justify-content:space-between;cursor:context-menu" oncontextmenu='showTargetCtxMenu(event,${JSON.stringify(s.host.hostId)},"",${JSON.stringify(s.host.label||s.host.name)},"device")'><div><strong style="font-size:15px">${s.host.label||s.host.name}</strong> <span class="mini-btn">${devBadge(s.os,s.host.name)} • ${s.os}</span></div><div style="display:flex;gap:8px;align-items:center"><button class="mini-btn" onclick='closeOverlay("allDrivesOverlay");openInSplitView(${JSON.stringify(s.host.hostId)})'>◫ Split View</button>${status}</div></div>`;
    if(s.online){
      html+=`<div class="drives-grid">`;
      s.drives.forEach(dr=>{
        const tot=Math.max(1,dr.totalBytes||1), used=Math.max(0,tot-(dr.freeBytes||0)), pct=Math.min(100,Math.round(used*100/tot));
        html+=`<div class="drive-card" onclick='jumpToDrive(${JSON.stringify(s.host.hostId)},${JSON.stringify(dr.path)})' oncontextmenu='showTargetCtxMenu(event,${JSON.stringify(s.host.hostId)},${JSON.stringify(dr.path)},${JSON.stringify(dr.name)},"drive")'><div style="display:flex;justify-content:space-between;font-weight:700;font-size:13px"><span>${dr.name}</span><span style="color:var(--primary)">${fmt(dr.freeBytes)} free</span></div><div class="bar"><div style="width:${pct}%"></div></div><div style="font-size:11px;color:var(--muted)">${fmt(used)} used (${pct}%) • ${fmt(tot)} total</div></div>`;
      });
      html+=`</div>`;
      if(s.quick.length){html+=`<div class="chip-row">`;s.quick.forEach(q=>{html+=`<button class="chip" onclick='jumpToDrive(${JSON.stringify(s.host.hostId)},${JSON.stringify(q.path)})' oncontextmenu='showTargetCtxMenu(event,${JSON.stringify(s.host.hostId)},${JSON.stringify(q.path)},${JSON.stringify(q.name)},"folder")'>📁 ${q.name}</button>`});html+=`</div>`;}
    }else html+=`<div style="font-size:12px;color:var(--danger)">${s.err||"Unreachable on Wi-Fi"}</div>`;
    card.innerHTML=html; body.appendChild(card);
  });
}
function jumpToDrive(hostId, path){closeOverlay("allDrivesOverlay");selectHost(hostId, path)}

/* Wi-Fi Discovery & PIN-Only Pairing Modal */
async function openDevicesModal(){document.getElementById("devicesModal").classList.add("open");await scanAndRenderDevices()}
async function scanAndRenderDevices(){
  const body=document.getElementById("devicesBody");
  body.innerHTML=`<div style="color:var(--muted);font-size:13px">Scanning Wi-Fi for PC, Laptop, Fold, Tablet & iPhone...</div>`;
  try{ const d=await sysFetch("/api/fleet/discover"); state.discovered=d.devices||[]; }catch{ state.discovered=[]; }
  renderDevicesBody();
}
function renderDevicesBody(){
  const body=document.getElementById("devicesBody"); body.innerHTML="";
  const pairedSec=document.createElement("div"); pairedSec.className="section-card";
  pairedSec.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center"><strong style="font-size:13px">Connected Devices (Tap to Switch)</strong><button class="mini-btn" onclick="scanAndRenderDevices()">Rescan Wi-Fi</button></div>`;
  state.hosts.forEach(h=>{
    const r=document.createElement("div"); r.className="list-row";
    r.innerHTML=`<span class="mini-btn">${devBadge(h.os,h.name)}</span><div style="flex:1"><div style="font-weight:700;font-size:13px">${h.label||h.name}</div><div style="font-size:11px;color:var(--muted)">${h.os} • ${h.ip||"Local"}:${h.port||48720}</div></div>${!h.isLocal?`<button class="mini-btn" onclick='event.stopPropagation();removePaired(${JSON.stringify(h.hostId)})'>Remove</button>`:""}`;
    r.onclick=()=>{closeDialog("devicesModal");selectHost(h.hostId)}; pairedSec.appendChild(r);
  });
  body.appendChild(pairedSec);

  const discSec=document.createElement("div"); discSec.className="section-card";
  discSec.innerHTML=`<strong style="font-size:13px;color:var(--primary)">Found on Wi-Fi — Enter PIN Only</strong>`;
  const others = state.discovered.filter(d=>d.hostId!==state.localHostId);
  if(!others.length) discSec.innerHTML+=`<div style="font-size:12px;color:var(--muted)">No other devices responded yet. Open DeckVault on your Laptop, Tab S8 Ultra, Fold, or iPhone and click Rescan.</div>`;
  else others.forEach(d=>{
    const ip=(d.ips&&d.ips[0])||"";
    const row=document.createElement("div"); row.className="list-row"; row.style.flexWrap="wrap";
    row.innerHTML=`<span class="mini-btn">${devBadge(d.os,d.deviceName)}</span><div style="flex:1;min-width:140px"><div style="font-weight:700;font-size:13px">${d.deviceName}</div><div style="font-size:11px;color:var(--muted)">${d.os} • ${ip} ${d.freeBytes>0?"• "+fmt(d.freeBytes)+" free":""}</div></div><input class="input" type="password" inputmode="numeric" maxlength="6" placeholder="6-digit PIN" id="pin_${d.hostId}" style="width:120px;padding:6px 9px"/><button class="pill-btn primary" onclick='pairDiscovered(${JSON.stringify(ip)},${d.port||48720},${JSON.stringify(d.deviceName)},"pin_${d.hostId}")'>Connect</button>`;
    discSec.appendChild(row);
  });
  body.appendChild(discSec);
}
async function pairDiscovered(ip, port, label, inputId){
  const pin=document.getElementById(inputId).value.trim();
  if(!pin)return showToast("Enter the 6-digit PIN shown on "+label);
  try{
    const res=await sysFetch("/api/fleet/pair",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ip,port,pin,label})});
    buildHostList(res.fleetHosts||[]); showToast("Connected to "+label); closeDialog("devicesModal");
    await selectHost(res.host.hostId);
  }catch(e){showToast("Pair failed: "+e.message)}
}
async function removePaired(hostId){
  const res=await sysFetch("/api/fleet/remove",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({hostId})});
  buildHostList(res.fleetHosts||[]);
  if(state.activeHostId===hostId) await selectHost(state.localHostId);
  renderDevicesBody();
}

/* VLC-Rival Cinema Video Player & Visual Cut / Crop Studio */
function isMobileHostObj(h){ return /android|ios|iphone|ipad/i.test(String(h?.os||"")) || /fold|tab|phone/i.test(String(h?.name||"")); }
function buildExecTargetOptions(sourceHostId){
  const localLbl = escHtml(state.localDeviceName || "This PC");
  let opts = `<option value="local" selected>Run on ${localLbl} (This PC — Fast &amp; Cancellable)</option>`;
  if(sourceHostId && sourceHostId !== state.localHostId){
    const h = state.hosts.find(x=>x.hostId===sourceHostId);
    if(h && !isMobileHostObj(h)){
      opts += `<option value="remote">Run on ${escHtml(h.label||h.name)} (Remote PC — No file transfer)</option>`;
    }
  }
  return opts;
}
function openFileViewer(f, openStudio, hostOverride="", startSec=0){
  const fHost = hostOverride || state.activeHostId;
  state.activeFile=f;
  state.activeFileHostId=fHost;
  const ext=("."+(f.extension||"")).toLowerCase();
  if(f.mediaType==="video") openVideoOverlay(f, openStudio, fHost, startSec);
  else if(f.mediaType==="image") openImageOverlay(f, fHost);
  else if(f.mediaType==="audio") openDocOverlay(f, `<audio src="${hostMediaUrl(fHost,"/api/stream",{path:f.path})}" controls autoplay style="width:min(560px,90vw)"></audio>`, fHost);
  else if(ext===".pdf") openDocOverlay(f, `<iframe src="${hostMediaUrl(fHost,"/api/stream",{path:f.path})}" style="width:100%;height:100%;border:0;border-radius:12px"></iframe>`, fHost);
  else if([".txt",".md",".json",".xml",".csv",".log",".py",".kt",".swift",".js",".html",".css",".ps1",".bat",".ini",".yaml",".yml"].includes(ext)){
    openDocOverlay(f, `<pre id="txtView" class="selectable" style="width:min(1000px,94vw);height:100%;overflow:auto;background:var(--panel);padding:16px;border-radius:14px;border:1px solid var(--border);font-size:12px;white-space:pre-wrap">Loading...</pre>`, fHost);
    fetch(hostMediaUrl(fHost,"/api/stream",{path:f.path})).then(r=>r.text()).then(t=>{const el=document.getElementById("txtView");if(el)el.textContent=t.slice(0,300000)});
  }else{
    openDocOverlay(f, `<div class="section-card" style="max-width:460px"><strong>${f.name}</strong><div style="font-size:12px;color:var(--muted)">Size: ${fmt(f.sizeBytes)}<br/>Path: ${f.path}</div></div>`, fHost);
  }
}

function ensureAudioBoost(v, createIfNeeded=false){
  try{
    if(!state.audioCtx){
      if(!createIfNeeded) return;
      const AC = window.AudioContext || window.webkitAudioContext;
      state.audioCtx = new AC();
      const src = state.audioCtx.createMediaElementSource(v);
      state.gainNode = state.audioCtx.createGain();
      src.connect(state.gainNode);
      state.gainNode.connect(state.audioCtx.destination);
    }
    if(state.audioCtx && state.audioCtx.state==="suspended") state.audioCtx.resume().catch(()=>{});
  }catch{}
}

function needsLiveTranscode(f){
  const vc = (f.meta?.videoCodec || "").toLowerCase();
  const ac = (f.meta?.audioCodec || "").toLowerCase();
  const ext = ("." + (f.extension || "")).toLowerCase();
  const fps = f.meta?.fps || 0;
  const nativeAudio = !ac || /^(aac|mp4a|mp3|opus|vorbis|flac)$/.test(ac);
  return !nativeAudio
    || ["hevc","h265","hev1","hvc1","mpeg4","msmpeg4v3","wmv3","vc1","prores","mpeg2video"].includes(vc)
    || [".mkv",".avi",".wmv",".flv",".mts",".m2ts",".ts",".vob",".mpg",".mpeg"].includes(ext)
    || fps > 90;
}

function reliableElementDurationSec(v){
  if(!v || state.isTranscode) return 0;
  const fd = v.duration;
  return (Number.isFinite(fd) && fd > 0.1) ? fd : 0;
}

function startTranscodeStream(startSec=0, force=false){
  if(!state.activeFile) return;
  const v=document.getElementById("vidEl");
  const fHost = state.activeFileHostId || state.activeHostId;
  state.isTranscode=true;
  state.forceTranscode=!!force;
  state.transcodeOffsetSec=Math.max(0, startSec);
  const wantLoop = (state.vidEndMode === "loop" && !state.abLoop && state.transcodeOffsetSec <= 0.05);
  state.isTranscodeLoop = wantLoop;
  v.src=hostMediaUrl(fHost, "/api/stream/playable", {
    path:state.activeFile.path,
    start:state.transcodeOffsetSec.toFixed(2),
    forceTranscode:state.forceTranscode ? "1" : "0",
    loop:wantLoop ? "1" : "0",
    v:Date.now()
  });
  v.playbackRate=parseFloat(document.getElementById("vidSpeed").value)||1;
  syncVidEndModeBtn();
  document.getElementById("vidCodecBadge").textContent=state.forceTranscode ? "LIVE H.264 STREAM" : "FAST STREAM";
  v.play().catch(()=>{});
}

function isNativeVideoSeekable(v){
  if(!v || state.isTranscode) return false;
  if(!Number.isFinite(v.duration) || v.duration <= 0.1) return false;
  try{
    if(!v.seekable || v.seekable.length === 0) return false;
    return v.seekable.end(v.seekable.length - 1) > 0.2;
  }catch{
    return false;
  }
}

function hideScrubPreviewOverlay(){
  if(state._scrubHideTimer){ clearTimeout(state._scrubHideTimer); state._scrubHideTimer = null; }
  const img = document.getElementById("vidScrubPreview");
  if(img) img.classList.remove("show");
  const hud = document.getElementById("vidScrubHud");
  if(hud && !state.draggingSeek && !state._wheelScrubbing) hud.classList.remove("show");
}

function seekVideoTo(sec, keepPreview=false){
  const v = document.getElementById("vidEl");
  const knownDur = state.vidDurationSec > 0.1 ? state.vidDurationSec : reliableElementDurationSec(v);
  const clamped = knownDur > 0.1 ? Math.max(0, Math.min(knownDur, sec)) : Math.max(0, sec);
  if(state.isTranscode || !isNativeVideoSeekable(v)){
    if(!keepPreview) hideScrubPreviewOverlay();
    else{
      if(state._scrubHideTimer) clearTimeout(state._scrubHideTimer);
      state._scrubHideTimer = setTimeout(hideScrubPreviewOverlay, 1600);
    }
    startTranscodeStream(clamped, !!state.forceTranscode);
    updateCinemaTimeHUD();
  }else{
    v.currentTime = clamped;
    hideScrubPreviewOverlay();
    updateCinemaTimeHUD();
  }
}

function applyResolvedVideoMeta(f, meta){
  if(!f || !meta || state.activeFile?.path !== f.path) return;
  f.meta = Object.assign({}, f.meta || {}, meta);
  const m = f.meta;
  document.getElementById("vidMeta").textContent = `${fmt(f.sizeBytes)} ${m.width?`• ${m.width}×${m.height}`:""} ${m.fps?`• ${Number(m.fps).toFixed(1)}fps`:""}`;
  if(!state.isTranscode){
    document.getElementById("vidCodecBadge").textContent = [fmtRes(m.width,m.height),m.videoCodec,m.audioCodec].filter(Boolean).join(" • ") || "VIDEO";
  }
  const dm = Number(m.durationMs) || 0;
  if(dm > 0){
    const d = dm / 1000.0;
    state.vidDurationSec = d;
    const inEl = document.getElementById("inRange"), outEl = document.getElementById("outRange");
    inEl.max = d; outEl.max = d;
    if(!state.userEditedTrim){
      inEl.value = 0;
      outEl.value = d;
      if(Array.isArray(state.edit?.segments) && state.edit.segments.length === 1){
        state.edit.segments[0].start = 0;
        state.edit.segments[0].end = d;
      }
      state.trimInitialized = true;
    }else{
      const curIn = Math.max(0, Math.min(d - 0.3, parseFloat(inEl.value) || 0));
      const curOut = Math.max(curIn + 0.3, Math.min(d, parseFloat(outEl.value) || d));
      inEl.value = curIn; outEl.value = curOut;
    }
    updateTrimUI();
    updateCinemaTimeHUD();
  }
}

function ensureAuthoritativeVideoDuration(f, fHost, openSeq){
  const delays = [0, 1100, 2800, 6000];
  const attempt = (idx) => {
    if(idx >= delays.length || state._vidOpenSeq !== openSeq || state.activeFile?.path !== f.path) return;
    if(state.vidDurationSec > 0.5 && f.meta?.width > 0) return;
    const qs = new URLSearchParams({path: f.path}).toString();
    hostApi(fHost, "/api/video/probe?" + qs, {silent:true})
      .then(res => {
        if(state._vidOpenSeq !== openSeq || state.activeFile?.path !== f.path) return;
        if(res?.meta?.durationMs > 0){
          applyResolvedVideoMeta(f, res.meta);
        }else{
          throw new Error("Duration pending");
        }
      })
      .catch(() => {
        if(state._vidOpenSeq !== openSeq || state.activeFile?.path !== f.path) return;
        sysFetch("/api/player/context?" + new URLSearchParams({path: f.path, hostId: fHost}).toString(), {silent:true})
          .then(ctx => {
            if(state._vidOpenSeq !== openSeq || state.activeFile?.path !== f.path) return;
            if(ctx?.file?.meta?.durationMs > 0){
              applyResolvedVideoMeta(f, ctx.file.meta);
            }else if(idx + 1 < delays.length){
              setTimeout(() => attempt(idx + 1), delays[idx + 1]);
            }
          })
          .catch(() => {
            if(idx + 1 < delays.length && state._vidOpenSeq === openSeq){
              setTimeout(() => attempt(idx + 1), delays[idx + 1]);
            }
          });
      });
  };
  attempt(0);
}

function openVideoOverlay(f, openStudio, hostOverride="", startSec=0){
  const fHost = hostOverride || state.activeFileHostId || state.activeHostId;
  state._vidOpenSeq = (state._vidOpenSeq || 0) + 1;
  const openSeq = state._vidOpenSeq;
  if(state._sbLoadTimer){ clearTimeout(state._sbLoadTimer); state._sbLoadTimer = null; }
  state.activeFile=f;
  state.activeFileHostId=fHost;
  state.edit = { cropActive:false, cropPreview:false, x:0, y:0, w:1, h:1, rotate:0, flipH:false, flipV:false, muteOut:false };
  state.abLoop = false;
  state.trimInitialized = false;
  state.userEditedTrim = false;
  state.isTranscode = false;
  state.isTranscodeLoop = false;
  state.forceTranscode = false;
  state.transcodeOffsetSec = 0;
  state.draggingSeek = false;
  state.dragTargetSec = 0;
  state.seekRaf = 0;
  state._wheelScrubbing = false;
  state._pendingNativeSeekSec = null;
  hideScrubPreviewOverlay();
  const scrubImgInit = document.getElementById("vidScrubPreview");
  if(scrubImgInit) scrubImgInit.removeAttribute("src");
  state.vidDurationSec = (f.meta?.durationMs || 0) / 1000.0;
  state.pendingStartSec = Math.max(0, Number(startSec) || 0);
  document.getElementById("vidFill").style.width = "0%";
  document.getElementById("vidBuf").style.width = "0%";
  const _phInit = document.getElementById("trimPlayhead");
  if(_phInit) _phInit.style.left = "0%";
  document.getElementById("vidTimeCode").textContent = state.vidDurationSec > 0.1
    ? `0:00.0 / ${fmtPrec(state.vidDurationSec)}`
    : "0:00.0 / ...";
  document.getElementById("abLoopBtn").textContent="A-B Loop: Off";
  document.getElementById("vidTitle").textContent=f.name;
  document.getElementById("vidTitle").title=f.path||f.name;
  const m=f.meta||{};
  const vParent = _parentDirOf(f.path || "");
  const vidMetaEl = document.getElementById("vidMeta");
  vidMetaEl.textContent=`${fmt(f.sizeBytes)} ${m.width?`• ${m.width}×${m.height}`:""} ${m.fps?`• ${m.fps.toFixed(1)}fps`:""}${vParent?` • 📁 ${vParent}`:""}`;
  vidMetaEl.title = f.path || "";
  document.getElementById("vidCodecBadge").textContent=[fmtRes(m.width,m.height),m.videoCodec,m.audioCodec].filter(Boolean).join(" • ")||"VIDEO";
  document.getElementById("editQualityMode").value=prefs.defaultTrimMode || "lossless";
  document.getElementById("editCrf").value=prefs.defaultCrf;
  document.getElementById("editRecycle").checked=prefs.recycleDefault;
  const editToEdits = document.getElementById("editToEditsFolder");
  if(editToEdits) editToEdits.checked = isEditsFolderEnabled(_parentDirOf(f.path) || state.currentPath);
  const stExec=document.getElementById("studioExecTarget");
  if(stExec){
    stExec.innerHTML=buildExecTargetOptions(fHost);
    stExec.style.display = (fHost !== state.localHostId && !isMobileHostObj(state.hosts.find(x=>x.hostId===fHost))) ? "" : "none";
  }
  const sqb=document.getElementById("studioQueueBtn"), seb=document.getElementById("exportEditBtn");
  if(sqb){ sqb.disabled=false; sqb.textContent="+ Add to Queue"; }
  if(seb && !state.activeStudioJobId){ seb.disabled=false; seb.textContent="Render & Save Edit"; }
  document.getElementById("vidSpeed").value=String(prefs.defaultSpeed);
  document.getElementById("vidFitSelect").value="contain";
  document.getElementById("vidAspectSelect").value="auto";
  document.getElementById("editSharpen").value="0";
  resetColorStudio();
  document.getElementById("editDeband").checked=false;
  document.getElementById("editStabilize").checked=false;
  document.getElementById("editNormAudio").checked=false;
  document.getElementById("editFadeSec").value="0";
  document.getElementById("editOutSpeed").value="1";
  const sBox=document.getElementById("studioProgressBox"); if(sBox && !state.activeStudioJobId) sBox.style.display="none";

  const v=document.getElementById("vidEl");
  v.pause();
  v.removeAttribute("src");
  v.load();
  const setVidBuf = (on) => {
    const b=document.getElementById("vidBufferBar");
    if(b) b.classList.toggle("active", !!on), b.classList.toggle("indeterminate", !!on);
  };
  v.onloadstart = () => setVidBuf(true);
  v.onwaiting = () => setVidBuf(true);
  v.onstalled = () => setVidBuf(true);
  v.oncanplay = () => setVidBuf(false);
  v.onplaying = () => {
    setVidBuf(false);
    if(!state.draggingSeek && !state._wheelScrubbing) hideScrubPreviewOverlay();
  };
  v.playbackRate=prefs.defaultSpeed;
  v.onerror = () => {
    setVidBuf(false);
    if(!state.isTranscode){
      showToast("Converting codec cleanly for playback...");
      startTranscodeStream(0, false);
    }else if(!state.forceTranscode){
      const cur = state.transcodeOffsetSec + (v.currentTime || 0);
      startTranscodeStream(cur, true);
    }
  };
  v.onloadeddata = () => {
    if(!state.isTranscode && v.videoWidth === 0){
      showToast("Switching to Live H.264 Stream...");
      startTranscodeStream(0);
    }else if(!state.draggingSeek && !state._wheelScrubbing){
      hideScrubPreviewOverlay();
    }
    layoutCinemaVideo();
  };
  v.onloadedmetadata=()=>{
    const fd = reliableElementDurationSec(v);
    let d = state.vidDurationSec > 0.1 ? state.vidDurationSec : fd;
    if(!state.isTranscode && fd > 0.1){
      d = state.vidDurationSec > 0.5 ? Math.max(state.vidDurationSec, fd) : fd;
      state.vidDurationSec = d;
    }else if(!state.isTranscode && (!Number.isFinite(v.duration) || v.duration <= 0.1) && state.vidDurationSec <= 0.1 && f.path){
      ensureAuthoritativeVideoDuration(f, fHost, openSeq);
    }
    if(!state.isTranscode && d > 0.2 && state.pendingStartSec > 0.2 && state.pendingStartSec < d){
      if(isNativeVideoSeekable(v)){
        v.currentTime = state.pendingStartSec;
      }else{
        startTranscodeStream(state.pendingStartSec, false);
      }
      state.pendingStartSec = 0;
    }
    if(d > 0.1){
      const inEl = document.getElementById("inRange"), outEl = document.getElementById("outRange");
      inEl.max = d; outEl.max = d;
      if(!state.trimInitialized || !state.userEditedTrim){
        inEl.value = 0; outEl.value = d;
        state.trimInitialized = true;
      }else{
        const curIn = Math.max(0, Math.min(d - 0.3, parseFloat(inEl.value) || 0));
        const curOut = Math.max(curIn + 0.3, Math.min(d, parseFloat(outEl.value) || d));
        inEl.value = curIn; outEl.value = curOut;
      }
      updateTrimUI();
    }
    updateCropBoxDOM();
    updateTransformButtons();
    updateCinemaTimeHUD();
    syncVidEndModeBtn();
  };
  v.ontimeupdate=updateCinemaTimeHUD;
  v.onseeking=updateCinemaTimeHUD;
  v.onseeked=()=>{
    updateCinemaTimeHUD();
    if(state._pendingNativeSeekSec !== null && !state.isTranscode && isNativeVideoSeekable(v)){
      const next = state._pendingNativeSeekSec;
      state._pendingNativeSeekSec = null;
      if(Math.abs((v.currentTime || 0) - next) > 0.04){
        v.currentTime = next;
      }
    }
  };
  v.onprogress=updateCinemaTimeHUD;
  v.onplay=()=>{document.getElementById("playPauseBtn").textContent="Pause";ensureAudioBoost(v, false);};
  v.onpause=()=>{document.getElementById("playPauseBtn").textContent="Play";};

  const sbRowInit = document.getElementById("sbCells");
  if(sbRowInit) sbRowInit.innerHTML = "";
  document.getElementById("cropLayer").classList.remove("active");
  document.getElementById("cropTopBtn").textContent="Crop Box (C)";
  document.getElementById("cropToggleBtn").textContent="Enable Crop Box";
  document.getElementById("studioDrawer").classList.toggle("open", !!openStudio);
  const vidOvOpen = document.getElementById("videoOverlay");
  vidOvOpen.classList.toggle("studio-open", !!openStudio);
  const topStBtn = document.getElementById("studioTopToggleBtn");
  if(topStBtn) topStBtn.textContent = openStudio ? "Exit Studio" : "Cut & Edit Studio";
  if(openStudio){
    applySavedStudioLayout();
    setStudioTab("adjust");
  }
  vidOvOpen.classList.remove("hud-idle");
  vidOvOpen.classList.add("open");
  wakeCinemaHud();
  updateTransformButtons();
  const inElInit = document.getElementById("inRange"), outElInit = document.getElementById("outRange");
  if(state.vidDurationSec > 0.1){
    inElInit.max = state.vidDurationSec; outElInit.max = state.vidDurationSec;
    inElInit.value = 0; outElInit.value = state.vidDurationSec;
    state.trimInitialized = true;
    updateTrimUI();
  }else{
    inElInit.max = 1; outElInit.max = 1;
    inElInit.value = 0; outElInit.value = 1;
    state.edit.segments = [];
    const pillsBox = document.getElementById("studioCutPills");
    if(pillsBox) pillsBox.innerHTML = "";
    const inLbl = document.getElementById("inLbl"), outLbl = document.getElementById("outLbl"), estLbl = document.getElementById("trimEstLbl");
    if(inLbl) inLbl.textContent = "0:00.0";
    if(outLbl) outLbl.textContent = "...";
    if(estLbl) estLbl.textContent = "Full clip";
    document.getElementById("trimMaskL").style.width = "0%";
    document.getElementById("trimMaskR").style.width = "0%";
    const win = document.getElementById("trimActiveWin"), hl = document.getElementById("trimHandleL"), hr = document.getElementById("trimHandleR");
    if(win){ win.style.left = "0%"; win.style.width = "100%"; }
    if(hl){ hl.style.left = "0%"; document.getElementById("trimTagL").textContent = "0:00.0"; }
    if(hr){ hr.style.left = "100%"; document.getElementById("trimTagR").textContent = "..."; }
    document.getElementById("vidAbBar").style.display = "none";
  }
  requestAnimationFrame(layoutCinemaVideo);

  if((!state.vidDurationSec || !f.meta?.width) && f.path){
    ensureAuthoritativeVideoDuration(f, fHost, openSeq);
  }
  state._sbLoadTimer = setTimeout(()=>{
    if(state._vidOpenSeq === openSeq && state.activeFile?.path === f.path){
      loadStoryboardCells(f.path);
    }
  }, 650);

  if(needsLiveTranscode(f)){
    startTranscodeStream(state.pendingStartSec || 0);
    state.pendingStartSec = 0;
  }else{
    v.src=hostMediaUrl(fHost,"/api/stream",{path:f.path, v:Date.now()});
    syncVidEndModeBtn();
    if(prefs.autoPlayVideos !== false){ v.play().catch(()=>{}); }
    else { v.pause(); document.getElementById("playPauseBtn").textContent="Play"; }
  }
}

function updateCinemaTimeHUD(){
  const v=document.getElementById("vidEl");
  const fd=reliableElementDurationSec(v);
  const knownDur = state.vidDurationSec > 0.1 ? state.vidDurationSec : fd;
  const cur=currentAbsVideoSec();
  if(!state.draggingSeek && !state._wheelScrubbing){
    if(knownDur > 0.1){
      const pct=Math.max(0, Math.min(100, (cur/knownDur)*100)).toFixed(2)+"%";
      document.getElementById("vidFill").style.width=pct;
      const ph=document.getElementById("trimPlayhead");
      if(ph) ph.style.left=pct;
      document.getElementById("vidTimeCode").textContent=`${fmtPrec(cur)} / ${fmtPrec(knownDur)}`;
    }else{
      document.getElementById("vidFill").style.width="0%";
      const ph=document.getElementById("trimPlayhead");
      if(ph) ph.style.left="0%";
      document.getElementById("vidTimeCode").textContent=`${fmtPrec(cur)} / ...`;
    }
  }
  const bufEl = document.getElementById("vidBuf");
  if(bufEl){
    if(state.isTranscode || knownDur <= 0.1 || v.buffered.length === 0){
      bufEl.style.width = "0%";
    }else{
      let bend = 0;
      for(let i = 0; i < v.buffered.length; i++){
        if(v.buffered.start(i) <= cur + 0.5 && v.buffered.end(i) >= cur){
          bend = v.buffered.end(i);
          break;
        }
      }
      bufEl.style.width = Math.max(0, Math.min(100, (bend / knownDur) * 100)).toFixed(1) + "%";
    }
  }
  if(state.abLoop && !v.seeking && knownDur > 0.1){
    const a=parseFloat(document.getElementById("inRange").value), b=parseFloat(document.getElementById("outRange").value);
    if(cur>=b || cur<a-0.4) seekVideoTo(a);
  }
}

function togglePlay(){ const v=document.getElementById("vidEl"); if(v.paused)v.play(); else v.pause(); }
function seekVideoRel(dt){
  seekVideoTo(currentAbsVideoSec() + dt);
}
function nudgeFrame(dir){ const v=document.getElementById("vidEl"); v.pause(); const fps=state.activeFile?.meta?.fps||30; seekVideoRel(dir/fps); }
function toggleMute(){ const v=document.getElementById("vidEl"); v.muted=!v.muted; document.getElementById("muteBtn").textContent=v.muted?"Muted":"Vol"; }
function setVolumePct(pct){
  const v=document.getElementById("vidEl"); v.muted=pct===0;
  document.getElementById("volLbl").textContent=pct+"%";
  ensureAudioBoost(v, pct>100);
  if(pct<=100){ v.volume=pct/100; if(state.gainNode) state.gainNode.gain.value=1.0; }
  else { v.volume=1.0; if(state.gainNode) state.gainNode.gain.value=pct/100; }
}
function setVideoFit(m){ layoutCinemaVideo(); }
function setVideoAspect(a){ layoutCinemaVideo(); }
async function openInPopoutPlayer(path="", hostId=""){
  const ov = document.getElementById("videoOverlay");
  if(ov && ov.classList.contains("open")){
    closeVideoOverlay();
  }else{
    const v = document.getElementById("vidEl");
    if(v && !v.paused){ v.pause(); }
  }
  try{
    await sysFetch("/api/system/popout-player", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({path: path || "", hostId: hostId || state.activeHostId || state.localHostId})
    });
    showToast("Opened Pop-Out Video Player");
  }catch(e){showToast("Pop-out failed: "+e.message)}
}
async function registerWindowsVideoPlayer(openSettings=true){
  try{
    const res = await sysFetch("/api/system/file-assoc/register", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({openSettings: !!openSettings})
    });
    showToast(res.message || "Registered DeckVault Player!");
  }catch(e){showToast("Registration failed: "+e.message)}
}
async function openPathInExternalPlayer(filePath, hostId=""){
  const fHost = hostId || state.activeHostId;
  if(!filePath) return;
  try{
    const payload = (fHost === state.localHostId)
      ? {path: filePath}
      : {url: new URL(hostMediaUrl(fHost, "/api/stream", {path: filePath}), window.location.origin).href};
    const res = await sysFetch("/api/system/open", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
    showToast("Opened in " + (res.player || "Player"));
  }catch(e){showToast("Could not open player: "+e.message)}
}
async function openInExternalPlayer(){
  if(!state.activeFile) return;
  const fHost = state.activeFileHostId || state.activeHostId;
  await openPathInExternalPlayer(state.activeFile.path, fHost);
}
function setVidSpeed(s){ document.getElementById("vidEl").playbackRate=parseFloat(s); }
function toggleAbLoop(){ state.abLoop=!state.abLoop; document.getElementById("abLoopBtn").textContent="A-B Loop: "+(state.abLoop?"On":"Off"); syncVidEndModeBtn(); updateTrimUI(); }
state.vidEndMode = localStorage.getItem("dv_vid_end_mode") || "off";
function syncVidEndModeBtn(){
  const b = document.getElementById("vidEndModeBtn");
  const v = document.getElementById("vidEl");
  if(v){
    v.loop = (state.vidEndMode === "loop" && !state.abLoop && !state.isTranscode);
  }
  if(!b) return;
  const lbl = state.vidEndMode === "loop" ? "Loop: On" : (state.vidEndMode === "next" ? "Auto-Next: On" : "End: Off");
  b.textContent = lbl;
  b.style.borderColor = state.vidEndMode !== "off" ? "var(--primary)" : "";
  b.style.color = state.vidEndMode !== "off" ? "var(--primary)" : "";
}
function cycleVidEndMode(){
  const order = ["off", "loop", "next"];
  const idx = (order.indexOf(state.vidEndMode) + 1) % order.length;
  state.vidEndMode = order[idx];
  localStorage.setItem("dv_vid_end_mode", state.vidEndMode);
  syncVidEndModeBtn();
  if(state.isTranscode && state.activeFile){
    if(state.vidEndMode !== "loop" && state.isTranscodeLoop){
      startTranscodeStream(currentAbsVideoSec(), !!state.forceTranscode);
    }else if(state.vidEndMode === "loop" && !state.isTranscodeLoop && currentAbsVideoSec() <= 0.5){
      startTranscodeStream(0, !!state.forceTranscode);
    }
  }
}
(()=>{
  const v = document.getElementById("vidEl");
  if(v){
    v.addEventListener("ended", ()=>{
      if(state.abLoop) return;
      if(state.vidEndMode === "loop"){
        if(state.isTranscode){
          startTranscodeStream(0, !!state.forceTranscode);
        }else{
          startTranscodeStream(0, true);
        }
      }else if(state.vidEndMode === "next"){
        stepVideo(1);
      }
    });
  }
  syncVidEndModeBtn();
})();
function clearCinemaHudIdle(){
  if(state._hudIdleTimer){ clearTimeout(state._hudIdleTimer); state._hudIdleTimer = null; }
  const ov = document.getElementById("videoOverlay");
  if(ov) ov.classList.remove("hud-idle");
}
function wakeCinemaHud(pinOpen=false){
  const ov = document.getElementById("videoOverlay");
  if(!ov) return;
  ov.classList.remove("hud-idle");
  if(state._hudIdleTimer){ clearTimeout(state._hudIdleTimer); state._hudIdleTimer = null; }
  const studioOpen = !!document.getElementById("studioDrawer")?.classList.contains("open");
  ov.classList.toggle("studio-open", studioOpen);
  if(!ov.classList.contains("open") || !ov.classList.contains("fullscreen-all")) return;
  if(pinOpen || studioOpen || state.draggingSeek || state._wheelScrubbing || state._hudHovering || state.edit?.cropActive) return;
  state._hudIdleTimer = setTimeout(()=>{
    const ovNow = document.getElementById("videoOverlay");
    const stNow = !!document.getElementById("studioDrawer")?.classList.contains("open");
    if(ovNow && ovNow.classList.contains("open") && ovNow.classList.contains("fullscreen-all")
       && !stNow && !state.draggingSeek && !state._wheelScrubbing && !state._hudHovering && !state.edit?.cropActive){
      ovNow.classList.add("hud-idle");
    }
  }, 2000);
}
function toggleCinemaFullscreen(forceVal=null){
  const ov = document.getElementById("videoOverlay");
  if(!ov) return;
  const wantFs = forceVal === null ? !ov.classList.contains("fullscreen-all") : !!forceVal;
  const wasFs = ov.classList.contains("fullscreen-all");
  ov.classList.toggle("fullscreen-all", wantFs);
  ov.classList.toggle("studio-open", !!document.getElementById("studioDrawer")?.classList.contains("open"));
  if(wantFs !== wasFs){
    if(window.pywebview?.api?.toggle_fullscreen){
      if(wantFs && !state._winFullscreen){
        state._winFullscreen = true;
        window.pywebview.api.toggle_fullscreen();
      }else if(!wantFs && state._winFullscreen){
        state._winFullscreen = false;
        window.pywebview.api.toggle_fullscreen();
      }
    }
  }
  if(wantFs) wakeCinemaHud();
  else clearCinemaHudIdle();
  requestAnimationFrame(layoutCinemaVideo);
  setTimeout(layoutCinemaVideo, 180);
}

/* Bind Fullscreen Mouse-Idle Auto-Hide Listeners */
(()=>{
  const ov = document.getElementById("videoOverlay");
  const topBar = document.getElementById("vidHudTop");
  const botBar = document.getElementById("vidHudBottom");
  if(ov){
    ov.addEventListener("mousemove", () => wakeCinemaHud());
    ov.addEventListener("mousedown", () => wakeCinemaHud());
    ov.addEventListener("touchstart", () => wakeCinemaHud(), {passive:true});
  }
  [topBar, botBar].forEach(bar => {
    if(!bar) return;
    bar.addEventListener("mouseenter", () => { state._hudHovering = true; wakeCinemaHud(true); });
    bar.addEventListener("mouseleave", () => { state._hudHovering = false; wakeCinemaHud(false); });
  });
})();

/* High-Frequency Live Scrub Preview, Drag & Wheel Fast-Forward (including .ts files) */
(()=>{
  const tl=document.getElementById("vidTimeline"), tip=document.getElementById("vidTip"), img=document.getElementById("vidTipImg"), tm=document.getElementById("vidTipTime");
  const stageImg=document.getElementById("vidScrubPreview"), scrubHud=document.getElementById("vidScrubHud");
  const cinemaWrap=document.getElementById("cinemaWrap");
  let scrubInFlight = false;
  let scrubPendingSec = null;
  let scrubReqSeq = 0;
  let lastNativePumpMs = 0;
  let tipFrameTimer = null;
  let tipReqSeq = 0;
  let wheelCommitTimer = null;

  const getDur = ()=>{
    const v=document.getElementById("vidEl");
    return state.vidDurationSec > 0.1 ? state.vidDurationSec : reliableElementDurationSec(v);
  };
  const fracFromEv = (e)=>{
    const r=tl.getBoundingClientRect();
    return Math.max(0, Math.min(0.999, (e.clientX-r.left)/Math.max(1, r.width)));
  };
  const updateBarVisuals = (targetSec, d)=>{
    state.dragTargetSec = targetSec;
    const pct = Math.max(0, Math.min(100, (targetSec / Math.max(0.1, d)) * 100)).toFixed(2) + "%";
    document.getElementById("vidFill").style.width = pct;
    const ph=document.getElementById("trimPlayhead");
    if(ph) ph.style.left = pct;
    document.getElementById("vidTimeCode").textContent = `${fmtPrec(targetSec)} / ${fmtPrec(d)}`;
    if(scrubHud){
      scrubHud.textContent = `${fmtPrec(targetSec)} / ${fmtPrec(d)}`;
      scrubHud.classList.add("show");
    }
  };
  const pumpRemoteScrubFrame = ()=>{
    if(scrubInFlight || scrubPendingSec === null || !state.activeFile) return;
    const sec = scrubPendingSec;
    scrubPendingSec = null;
    const fHost = state.activeFileHostId || state.activeHostId;
    const fPath = state.activeFile.path;
    const openSeq = state._vidOpenSeq;
    const mySeq = ++scrubReqSeq;
    scrubInFlight = true;
    const url = hostMediaUrl(fHost, "/api/video/frame", {path: fPath, ms: Math.max(0, Math.round(sec * 1000)), w: 854, fast: 1});
    const loader = new Image();
    loader.onload = ()=>{
      scrubInFlight = false;
      if(state._vidOpenSeq === openSeq && state.activeFile?.path === fPath && mySeq === scrubReqSeq && stageImg){
        stageImg.src = url;
        stageImg.classList.add("show");
        layoutCinemaVideo();
      }
      if(scrubPendingSec !== null) pumpRemoteScrubFrame();
    };
    loader.onerror = ()=>{
      scrubInFlight = false;
      if(scrubPendingSec !== null) pumpRemoteScrubFrame();
    };
    loader.src = url;
  };
  const liveScrubTo = (targetSec, d)=>{
    updateBarVisuals(targetSec, d);
    const v = document.getElementById("vidEl");
    if(!state.isTranscode && isNativeVideoSeekable(v)){
      const now = performance.now();
      if(!v.seeking && (now - lastNativePumpMs >= 32)){
        lastNativePumpMs = now;
        state._pendingNativeSeekSec = null;
        v.currentTime = targetSec;
      }else{
        state._pendingNativeSeekSec = targetSec;
      }
    }else{
      scrubPendingSec = targetSec;
      pumpRemoteScrubFrame();
    }
  };

  tl.onmousemove=(e)=>{
    const d=getDur(); if(!d||!state.activeFile)return;
    const fHost=state.activeFileHostId || state.activeHostId;
    const r=tl.getBoundingClientRect(), frac=fracFromEv(e);
    const hoverSec = frac * d;
    const idx=Math.floor(frac*16), col=idx%4, row=Math.floor(idx/4);
    const sb=hostMediaUrl(fHost,"/api/video/storyboard",{path:state.activeFile.path, cols:4, rows:4});
    tip.style.display="flex"; tip.style.left=Math.max(76,Math.min(r.width-76, e.clientX-r.left))+"px";
    if(img.dataset.sbUrl !== sb){
      img.dataset.sbUrl = sb;
      img.style.backgroundImage=`url("${sb}")`; img.style.backgroundSize="400% 400%";
    }
    if(!img.dataset.liveFrameMode){
      img.style.backgroundPosition=`${col*(100/3)}% ${row*(100/3)}%`;
    }else{
      img.style.backgroundImage=`url("${sb}")`; img.style.backgroundSize="400% 400%";
      img.style.backgroundPosition=`${col*(100/3)}% ${row*(100/3)}%`;
      delete img.dataset.liveFrameMode;
    }
    tm.textContent=fmtPrec(hoverSec);
    if(!state.draggingSeek && d > 15){
      if(tipFrameTimer) clearTimeout(tipFrameTimer);
      const openSeq = state._vidOpenSeq;
      const fPath = state.activeFile.path;
      const tSeq = ++tipReqSeq;
      tipFrameTimer = setTimeout(()=>{
        if(state.draggingSeek || state._vidOpenSeq !== openSeq || state.activeFile?.path !== fPath) return;
        const fUrl = hostMediaUrl(fHost, "/api/video/frame", {path: fPath, ms: Math.max(0, Math.round(hoverSec * 1000)), w: 320, fast: 1});
        const ti = new Image();
        ti.onload = ()=>{
          if(tSeq !== tipReqSeq || state.draggingSeek || tip.style.display === "none") return;
          img.style.backgroundImage = `url("${fUrl}")`;
          img.style.backgroundSize = "cover";
          img.style.backgroundPosition = "center";
          img.dataset.liveFrameMode = "1";
        };
        ti.src = fUrl;
      }, 95);
    }
  };
  tl.onmouseleave=()=>{
    if(tipFrameTimer){ clearTimeout(tipFrameTimer); tipFrameTimer = null; }
    if(!state.draggingSeek) tip.style.display="none";
  };
  tl.onmousedown=(e)=>{
    if(e.button !== 0) return;
    const d=getDur(); if(!d) return;
    if(tipFrameTimer){ clearTimeout(tipFrameTimer); tipFrameTimer = null; }
    const frac=fracFromEv(e);
    state.draggingSeek = true;
    tl.classList.add("scrubbing");
    wakeCinemaHud(true);
    liveScrubTo(frac * d, d);
  };
  window.addEventListener("mousemove", (e)=>{
    if(!state.draggingSeek) return;
    const d=getDur(); if(!d) return;
    const frac=fracFromEv(e);
    liveScrubTo(frac * d, d);
  });
  window.addEventListener("mouseup", ()=>{
    if(state.draggingSeek){
      state.draggingSeek = false;
      tl.classList.remove("scrubbing");
      tip.style.display = "none";
      if(scrubHud) scrubHud.classList.remove("show");
      scrubPendingSec = null;
      const hasPreview = !!stageImg?.classList.contains("show");
      seekVideoTo(state.dragTargetSec, hasPreview);
      wakeCinemaHud(false);
    }
  });

  /* Mouse-Wheel Fast-Forward Scrubbing on Timeline (and Shift+Wheel on Video Stage) */
  const handleWheelScrub = (e)=>{
    const d = getDur();
    if(!d || !state.activeFile) return;
    e.preventDefault();
    e.stopPropagation();
    wakeCinemaHud();
    const dir = e.deltaY < 0 ? 1 : -1;
    let step;
    if(e.ctrlKey){
      step = 1;
    }else if(e.shiftKey){
      step = Math.max(10, Math.min(90, d * 0.035));
    }else{
      step = d > 1800 ? Math.max(5, Math.min(30, d * 0.008)) : Math.max(2, Math.min(15, Number(prefs.seekStep) || 5));
    }
    const baseSec = state._wheelScrubbing ? state.dragTargetSec : currentAbsVideoSec();
    const nextSec = Math.max(0, Math.min(Math.max(0, d - 0.1), baseSec + dir * step));
    state._wheelScrubbing = true;
    liveScrubTo(nextSec, d);
    if(wheelCommitTimer) clearTimeout(wheelCommitTimer);
    const v = document.getElementById("vidEl");
    const isNative = !state.isTranscode && isNativeVideoSeekable(v);
    wheelCommitTimer = setTimeout(()=>{
      state._wheelScrubbing = false;
      if(scrubHud && !state.draggingSeek) scrubHud.classList.remove("show");
      if(!isNative){
        const hasPreview = !!stageImg?.classList.contains("show");
        seekVideoTo(state.dragTargetSec, hasPreview);
      }else{
        v.currentTime = state.dragTargetSec;
        updateCinemaTimeHUD();
      }
      wakeCinemaHud(false);
    }, isNative ? 140 : 240);
  };
  tl.addEventListener("wheel", handleWheelScrub, {passive:false});
  if(cinemaWrap){
    cinemaWrap.addEventListener("wheel", (e)=>{
      if(e.shiftKey || e.target.closest("#vidTimeline")) handleWheelScrub(e);
    }, {passive:false});
  }
})();

function loadStoryboardCells(path){
  const fHost=state.activeFileHostId || state.activeHostId;
  const sbUrl=hostMediaUrl(fHost,"/api/video/storyboard",{path, cols:4, rows:4});
  const row=document.getElementById("sbCells"); row.innerHTML="";
  for(let r=0;r<4;r++)for(let c=0;c<4;c++){
    const d=document.createElement("div"); d.className="sb-cell";
    d.style.backgroundImage=`url("${sbUrl}")`; d.style.backgroundPosition=`${c*(100/3)}% ${r*(100/3)}%`;
    row.appendChild(d);
  }
}
function seekFromStoryboard(e){
  const v=document.getElementById("vidEl");
  const d=state.vidDurationSec > 0.1 ? state.vidDurationSec : reliableElementDurationSec(v), r=document.getElementById("sbFrames").getBoundingClientRect();
  if(d>0) seekVideoTo(((e.clientX-r.left)/r.width)*d);
}
function toggleStudioDrawer(){
  const ov = document.getElementById("videoOverlay");
  const open = document.getElementById("studioDrawer").classList.toggle("open");
  ov?.classList.toggle("studio-open", open);
  const topBtn = document.getElementById("studioTopToggleBtn");
  if(topBtn) topBtn.textContent = open ? "Exit Studio" : "Cut & Edit Studio";
  if(open) applySavedStudioLayout();
  wakeCinemaHud(open);
  requestAnimationFrame(layoutCinemaVideo);
  setTimeout(layoutCinemaVideo, 80);
}
function applySavedStudioLayout(){
  const insp = document.getElementById("studioInspector");
  const drawer = document.getElementById("studioDrawer");
  const ov = document.getElementById("videoOverlay");
  const savedW = Number(localStorage.getItem("dv_studio_insp_w")) || 340;
  const savedH = Number(localStorage.getItem("dv_studio_tl_h")) || 205;
  const collapsed = localStorage.getItem("dv_studio_insp_collapsed") === "1";
  if(insp) insp.style.width = Math.max(250, Math.min(560, savedW)) + "px";
  if(drawer) drawer.style.height = Math.max(110, Math.min(window.innerHeight * 0.5, savedH)) + "px";
  if(ov) ov.classList.toggle("insp-collapsed", collapsed);
}
function setStudioTab(tab){
  const names = ["adjust","crop","audio","export"];
  const chosen = names.includes(tab) ? tab : "adjust";
  const ov = document.getElementById("videoOverlay");
  if(ov && ov.classList.contains("insp-collapsed")){
    ov.classList.remove("insp-collapsed");
    try{ localStorage.setItem("dv_studio_insp_collapsed","0"); }catch{}
  }
  document.querySelectorAll(".cc-tab").forEach(b=>b.classList.toggle("active", b.dataset.cctab===chosen));
  names.forEach(n=>{
    const p = document.getElementById("ccPanel" + n.charAt(0).toUpperCase() + n.slice(1));
    if(p) p.classList.toggle("active", n===chosen);
  });
  requestAnimationFrame(layoutCinemaVideo);
}
function toggleStudioInspector(){
  const ov = document.getElementById("videoOverlay");
  if(!ov) return;
  const collapsed = ov.classList.toggle("insp-collapsed");
  try{ localStorage.setItem("dv_studio_insp_collapsed", collapsed ? "1" : "0"); }catch{}
  requestAnimationFrame(layoutCinemaVideo);
  setTimeout(layoutCinemaVideo, 60);
}
function setStudioPreviewSize(sz){
  const ov = document.getElementById("videoOverlay");
  const drawer = document.getElementById("studioDrawer");
  const insp = document.getElementById("studioInspector");
  document.querySelectorAll(".cc-size-btn").forEach(b=>b.classList.toggle("active", b.textContent.trim().toLowerCase()===sz));
  if(sz === "max"){
    ov?.classList.add("insp-collapsed");
    if(drawer) drawer.style.height = "116px";
    try{ localStorage.setItem("dv_studio_insp_collapsed","1"); localStorage.setItem("dv_studio_tl_h","116"); }catch{}
  }else if(sz === "lg"){
    ov?.classList.remove("insp-collapsed");
    if(insp) insp.style.width = "290px";
    if(drawer) drawer.style.height = "165px";
    try{ localStorage.setItem("dv_studio_insp_collapsed","0"); localStorage.setItem("dv_studio_insp_w","290"); localStorage.setItem("dv_studio_tl_h","165"); }catch{}
  }else if(sz === "md"){
    ov?.classList.remove("insp-collapsed");
    if(insp) insp.style.width = "350px";
    if(drawer) drawer.style.height = "225px";
    try{ localStorage.setItem("dv_studio_insp_collapsed","0"); localStorage.setItem("dv_studio_insp_w","350"); localStorage.setItem("dv_studio_tl_h","225"); }catch{}
  }else{
    ov?.classList.remove("insp-collapsed");
    if(insp) insp.style.width = "420px";
    if(drawer) drawer.style.height = "285px";
    try{ localStorage.setItem("dv_studio_insp_collapsed","0"); localStorage.setItem("dv_studio_insp_w","420"); localStorage.setItem("dv_studio_tl_h","285"); }catch{}
  }
  requestAnimationFrame(layoutCinemaVideo);
  setTimeout(layoutCinemaVideo, 60);
}
function splitStudioCutAtPlayhead(){
  state.userEditedTrim = true;
  const d = Math.max(0.5, parseFloat(document.getElementById("outRange").max)||1);
  const segs = state.edit.segments || [{start:0, end:d}];
  const cur = currentAbsVideoSec();
  const idx = segs.findIndex(s => cur > s.start + 0.25 && cur < s.end - 0.25);
  if(idx < 0){ showToast("Move playhead inside a cut segment to split"); return; }
  const target = segs[idx];
  const left = {start: target.start, end: Number(cur.toFixed(2))};
  const right = {start: Number(cur.toFixed(2)), end: target.end};
  segs.splice(idx, 1, left, right);
  state.edit.segments = segs;
  state.edit.activeSegIdx = idx + 1;
  document.getElementById("inRange").value = right.start;
  document.getElementById("outRange").value = right.end;
  updateTrimUI();
  showToast(`Split at ${fmtPrec(cur)} (${segs.length} cuts)`);
}
(()=>{
  const vSplit = document.getElementById("studioVertSplitter");
  const hSplit = document.getElementById("studioHorizSplitter");
  if(vSplit){
    vSplit.addEventListener("mousedown", (e)=>{
      e.preventDefault();
      const insp = document.getElementById("studioInspector");
      if(!insp) return;
      vSplit.classList.add("dragging");
      const sx = e.clientX, sw = insp.getBoundingClientRect().width;
      const move = (ev)=>{
        const nw = Math.max(250, Math.min(560, sw - (ev.clientX - sx)));
        insp.style.width = nw + "px";
        layoutCinemaVideo();
      };
      const up = ()=>{
        vSplit.classList.remove("dragging");
        try{ localStorage.setItem("dv_studio_insp_w", String(Math.round(insp.getBoundingClientRect().width))); }catch{}
        window.removeEventListener("mousemove", move);
        window.removeEventListener("mouseup", up);
      };
      window.addEventListener("mousemove", move);
      window.addEventListener("mouseup", up);
    });
  }
  if(hSplit){
    hSplit.addEventListener("mousedown", (e)=>{
      e.preventDefault();
      const drawer = document.getElementById("studioDrawer");
      if(!drawer) return;
      hSplit.classList.add("dragging");
      const sy = e.clientY, sh = drawer.getBoundingClientRect().height;
      const move = (ev)=>{
        const nh = Math.max(110, Math.min(Math.round(window.innerHeight * 0.56), sh - (ev.clientY - sy)));
        drawer.style.height = nh + "px";
        layoutCinemaVideo();
      };
      const up = ()=>{
        hSplit.classList.remove("dragging");
        try{ localStorage.setItem("dv_studio_tl_h", String(Math.round(drawer.getBoundingClientRect().height))); }catch{}
        window.removeEventListener("mousemove", move);
        window.removeEventListener("mouseup", up);
      };
      window.addEventListener("mousemove", move);
      window.addEventListener("mouseup", up);
    });
  }
})();
function onTrimSlider(){
  state.trimInitialized = true;
  state.userEditedTrim = true;
  let a=parseFloat(document.getElementById("inRange").value), b=parseFloat(document.getElementById("outRange").value);
  if(a>b-0.3){ a=Math.max(0,b-0.3); document.getElementById("inRange").value=a; }
  updateTrimUI();
}
function ensureStudioSegments(dur){
  if(!Array.isArray(state.edit.segments) || state.edit.segments.length===0){
    state.edit.segments=[{start:0, end:dur||0}];
    state.edit.activeSegIdx=0;
  }
  if(state.edit.activeSegIdx<0 || state.edit.activeSegIdx>=state.edit.segments.length){
    state.edit.activeSegIdx=0;
  }
  return state.edit.segments[state.edit.activeSegIdx];
}
function renderStudioCutPills(){
  const box=document.getElementById("studioCutPills");
  if(!box) return;
  const segs=state.edit.segments||[];
  const activeIdx=state.edit.activeSegIdx||0;
  box.innerHTML=segs.map((seg,idx)=>`
    <button type="button" class="dv-cut-pill ${idx===activeIdx?"active":""}" onclick="selectStudioCut(${idx})">
      <span>Cut ${idx+1} · ${fmtPrec(seg.start)}–${fmtPrec(seg.end)}</span>
      ${segs.length>1?`<span class="dv-cut-del" onclick="removeStudioCut(${idx}, event)" title="Remove cut">×</span>`:""}
    </button>
  `).join("");
}
function addStudioCut(){
  state.userEditedTrim = true;
  const d=Math.max(0.5, parseFloat(document.getElementById("outRange").max)||1);
  const segs=state.edit.segments||[{start:0,end:d}];
  const last=segs[segs.length-1]||{end:0};
  let newStart=Math.min(Math.max(0, d-0.5), (last.end||0)+1.0);
  const cur=currentAbsVideoSec();
  if(cur>0.2 && cur<d-0.5) newStart=cur;
  if(newStart>=d-0.3) newStart=Math.max(0, d-3.0);
  const newEnd=Math.min(d, newStart+Math.min(4.0, Math.max(0.5, d-newStart)));
  segs.push({start:Number(newStart.toFixed(2)), end:Number(newEnd.toFixed(2))});
  state.edit.segments=segs;
  state.edit.activeSegIdx=segs.length-1;
  document.getElementById("inRange").value=newStart;
  document.getElementById("outRange").value=newEnd;
  updateTrimUI();
  seekVideoTo(newStart);
}
function selectStudioCut(idx){
  const segs=state.edit.segments||[];
  if(idx<0 || idx>=segs.length) return;
  state.edit.activeSegIdx=idx;
  const seg=segs[idx];
  document.getElementById("inRange").value=seg.start;
  document.getElementById("outRange").value=seg.end;
  updateTrimUI();
  seekVideoTo(seg.start);
}
function removeStudioCut(idx, ev){
  if(ev && ev.stopPropagation) ev.stopPropagation();
  const segs=state.edit.segments||[];
  if(segs.length<=1) return;
  state.userEditedTrim = true;
  segs.splice(idx, 1);
  if(state.edit.activeSegIdx>=segs.length) state.edit.activeSegIdx=segs.length-1;
  const seg=segs[state.edit.activeSegIdx];
  document.getElementById("inRange").value=seg.start;
  document.getElementById("outRange").value=seg.end;
  updateTrimUI();
}
function updateTrimUI(){
  const a=parseFloat(document.getElementById("inRange").value), b=parseFloat(document.getElementById("outRange").value), d=Math.max(0.01,parseFloat(document.getElementById("outRange").max)||1);
  const activeSeg=ensureStudioSegments(d);
  activeSeg.start=a; activeSeg.end=b;
  const aPct=Math.max(0,Math.min(100,(a/d)*100)), bPct=Math.max(aPct,Math.min(100,(b/d)*100));
  document.getElementById("inLbl").textContent=fmtPrec(a);
  document.getElementById("outLbl").textContent=fmtPrec(b);
  document.getElementById("trimMaskL").style.width=aPct.toFixed(2)+"%";
  document.getElementById("trimMaskR").style.width=(100-bPct).toFixed(2)+"%";
  const win=document.getElementById("trimActiveWin"), hl=document.getElementById("trimHandleL"), hr=document.getElementById("trimHandleR");
  if(win){ win.style.left=aPct.toFixed(2)+"%"; win.style.width=(bPct-aPct).toFixed(2)+"%"; }
  if(hl){ hl.style.left=aPct.toFixed(2)+"%"; document.getElementById("trimTagL").textContent=fmtPrec(a); }
  if(hr){ hr.style.left=bPct.toFixed(2)+"%"; document.getElementById("trimTagR").textContent=fmtPrec(b); }
  const ab=document.getElementById("vidAbBar");
  ab.style.display=state.abLoop?"block":"none";
  ab.style.left=aPct.toFixed(2)+"%"; ab.style.width=Math.max(0,bPct-aPct).toFixed(2)+"%";
  const segs=state.edit.segments||[{start:a,end:b}];
  const totalSec=segs.reduce((acc,s)=>acc+Math.max(0,(s.end||0)-(s.start||0)),0);
  const estRatio=Math.max(0,totalSec)/d, sz=state.activeFile?.sizeBytes||0;
  document.getElementById("trimEstLbl").textContent=segs.length>1
    ? `Stitched (${segs.length} cuts): ${fmtPrec(totalSec)} (~${fmt(sz*estRatio)})`
    : `Clip: ${fmtPrec(b-a)} (~${fmt(sz*estRatio)})`;
  renderStudioCutPills();
}
function currentAbsVideoSec(){
  const raw = (state.isTranscode ? state.transcodeOffsetSec : 0) + (document.getElementById("vidEl").currentTime||0);
  if(state.isTranscode && state.isTranscodeLoop && state.vidDurationSec > 0.5){
    return raw % state.vidDurationSec;
  }
  return raw;
}
function autoPreviewCut(){
  const a=parseFloat(document.getElementById("inRange").value);
  state.abLoop=true;
  document.getElementById("abLoopBtn").textContent="A-B Loop: On";
  if(hasActiveCrop()) setCropPreview(true);
  updateTrimUI();
  seekVideoTo(a);
  document.getElementById("vidEl").play().catch(()=>{});
}
function setTrimFromPlayhead(isIn){
  state.trimInitialized = true;
  state.userEditedTrim = true;
  const cur=currentAbsVideoSec();
  if(isIn) document.getElementById("inRange").value=Math.min(cur,parseFloat(document.getElementById("outRange").value)-0.3);
  else document.getElementById("outRange").value=Math.max(cur,parseFloat(document.getElementById("inRange").value)+0.3);
  updateTrimUI();
}
function nudgeTrim(isIn, dt){
  state.trimInitialized = true;
  state.userEditedTrim = true;
  const el=document.getElementById(isIn?"inRange":"outRange");
  el.value=Math.max(0,Math.min(parseFloat(el.max),parseFloat(el.value)+dt));
  onTrimSlider(); autoPreviewCut();
}
function previewTrim(){ autoPreviewCut(); }

/* Draggable Cut Bars on Storyboard Strip */
(()=>{
  const strip=document.getElementById("sbStrip");
  if(!strip) return;
  let lastSeekTs=0;
  const startDrag=(ev, which)=>{
    ev.preventDefault(); ev.stopPropagation();
    state.trimInitialized = true;
    state.userEditedTrim = true;
    const el=document.getElementById(which==="in"?"trimHandleL":"trimHandleR");
    el.classList.add("active");
    const v=document.getElementById("vidEl");
    v.pause();
    const move=(m)=>{
      const cx=m.touches ? m.touches[0].clientX : m.clientX;
      const r=strip.getBoundingClientRect(), d=Math.max(0.5, parseFloat(document.getElementById("outRange").max)||state.vidDurationSec||1);
      const frac=Math.max(0, Math.min(1, (cx-r.left)/Math.max(1,r.width)));
      const sec=frac*d;
      const inEl=document.getElementById("inRange"), outEl=document.getElementById("outRange");
      if(which==="in"){
        inEl.value=Math.max(0, Math.min(parseFloat(outEl.value)-0.3, sec));
      }else{
        outEl.value=Math.min(d, Math.max(parseFloat(inEl.value)+0.3, sec));
      }
      updateTrimUI();
      const now=performance.now();
      if(!state.isTranscode && now-lastSeekTs>65){
        lastSeekTs=now;
        v.currentTime=parseFloat((which==="in"?inEl:outEl).value);
      }
    };
    const up=()=>{
      el.classList.remove("active");
      window.removeEventListener("mousemove",move);
      window.removeEventListener("mouseup",up);
      window.removeEventListener("touchmove",move);
      window.removeEventListener("touchend",up);
      autoPreviewCut();
    };
    window.addEventListener("mousemove",move);
    window.addEventListener("mouseup",up);
    window.addEventListener("touchmove",move,{passive:false});
    window.addEventListener("touchend",up);
  };
  document.getElementById("trimHandleL").onmousedown=(e)=>startDrag(e,"in");
  document.getElementById("trimHandleR").onmousedown=(e)=>startDrag(e,"out");
  document.getElementById("trimHandleL").ontouchstart=(e)=>startDrag(e,"in");
  document.getElementById("trimHandleR").ontouchstart=(e)=>startDrag(e,"out");
})();

/* Oriented Video Layout & Visual Crop Box */
function hasActiveCrop(){
  const e=state.edit;
  return e.x>0.005 || e.y>0.005 || e.w<0.995 || e.h<0.995;
}
function getOrientedVideoDims(){
  const v=document.getElementById("vidEl");
  const natW=v.videoWidth || state.activeFile?.meta?.width || 16;
  const natH=v.videoHeight || state.activeFile?.meta?.height || 9;
  const oddRot=(state.edit.rotate % 180) !== 0;
  return { natW, natH, oriW: oddRot ? natH : natW, oriH: oddRot ? natW : natH, oddRot };
}
function layoutCinemaVideo(){
  const wrap=document.getElementById("cinemaWrap"), box=document.getElementById("videoBox"), stage=document.getElementById("videoStage"), v=document.getElementById("vidEl");
  if(!wrap || !box || !stage || !v) return;
  const wrapW=Math.max(40, wrap.clientWidth), wrapH=Math.max(40, wrap.clientHeight);
  const { oriW, oriH, oddRot } = getOrientedVideoDims();
  const e=state.edit;
  const fitVal=document.getElementById("vidFitSelect")?.value || "contain";
  const aspectVal=document.getElementById("vidAspectSelect")?.value || "auto";
  const arMap={"9-16":9/16,"16-9":16/9,"4-3":4/3,"1-1":1};

  let boxW, boxH, stageW, stageH, stageL=0, stageT=0;
  if(e.cropPreview && hasActiveCrop()){
    const cW=Math.max(0.05, e.w)*oriW, cH=Math.max(0.05, e.h)*oriH;
    const s=Math.min(wrapW/cW, wrapH/cH);
    boxW=Math.max(20, Math.round(cW*s));
    boxH=Math.max(20, Math.round(cH*s));
    stageW=oriW*s; stageH=oriH*s;
    stageL=-(e.x*stageW); stageT=-(e.y*stageH);
  }else if(e.cropActive || (fitVal==="contain" && aspectVal==="auto")){
    const s=Math.min(wrapW/oriW, wrapH/oriH);
    boxW=Math.max(20, Math.round(oriW*s));
    boxH=Math.max(20, Math.round(oriH*s));
    stageW=boxW; stageH=boxH;
  }else if(fitVal==="fill" && aspectVal==="auto"){
    boxW=wrapW; boxH=wrapH; stageW=wrapW; stageH=wrapH;
  }else{
    const targetRatio=arMap[aspectVal] || (wrapW/wrapH);
    const bs=Math.min(wrapW/targetRatio, wrapH/1);
    boxW=Math.max(20, Math.round(targetRatio*bs));
    boxH=Math.max(20, Math.round(bs));
    if(fitVal==="fill"){ stageW=boxW; stageH=boxH; }
    else{
      const vs=fitVal==="cover" ? Math.max(boxW/oriW, boxH/oriH) : Math.min(boxW/oriW, boxH/oriH);
      stageW=oriW*vs; stageH=oriH*vs;
      stageL=(boxW-stageW)/2; stageT=(boxH-stageH)/2;
    }
  }

  box.style.width=boxW+"px"; box.style.height=boxH+"px";
  stage.style.width=stageW+"px"; stage.style.height=stageH+"px";
  stage.style.left=stageL+"px"; stage.style.top=stageT+"px";

  const vidW=oddRot ? stageH : stageW, vidH=oddRot ? stageW : stageH;
  const xform=`translate(-50%,-50%) scale(${e.flipH?-1:1},${e.flipV?-1:1}) rotate(${e.rotate}deg)`;
  v.style.width=vidW+"px"; v.style.height=vidH+"px";
  v.style.transform=xform;
  const sp=document.getElementById("vidScrubPreview");
  if(sp){
    sp.style.width=vidW+"px"; sp.style.height=vidH+"px";
    sp.style.transform=xform;
  }
  updateCropBoxDOM();
}
function setCropPreview(on){
  if(on && !hasActiveCrop()){
    showToast("Drag Crop Box handles first to preview crop");
    if(!state.edit.cropActive) toggleCropOverlay();
    return;
  }
  state.edit.cropPreview=!!on;
  if(state.edit.cropPreview) state.edit.cropActive=false;
  document.getElementById("cropLayer").classList.toggle("active", state.edit.cropActive);
  document.getElementById("cropPreviewBadge").classList.toggle("open", state.edit.cropPreview);
  updateTransformButtons();
  layoutCinemaVideo();
}
function toggleCropPreview(ev){
  if(ev) ev.stopPropagation();
  if(state.edit.cropPreview){
    state.edit.cropPreview=false;
    state.edit.cropActive=true;
    document.getElementById("cropLayer").classList.add("active");
    document.getElementById("cropPreviewBadge").classList.remove("open");
    updateTransformButtons();
    layoutCinemaVideo();
  }else{
    setCropPreview(true);
  }
}
function toggleCropOverlay(ev){
  if(ev) ev.stopPropagation();
  state.edit.cropPreview=false;
  document.getElementById("cropPreviewBadge").classList.remove("open");
  state.edit.cropActive = !state.edit.cropActive;
  if(state.edit.cropActive){
    if(state.edit.w>0.99 && state.edit.h>0.99){ state.edit.x=0.1; state.edit.y=0.1; state.edit.w=0.8; state.edit.h=0.8; }
    document.getElementById("vidAspectSelect").value="auto";
    document.getElementById("vidFitSelect").value="contain";
    if(!document.getElementById("studioDrawer").classList.contains("open")){
      document.getElementById("studioDrawer").classList.add("open");
      document.getElementById("videoOverlay")?.classList.add("studio-open");
      const topStBtn = document.getElementById("studioTopToggleBtn");
      if(topStBtn) topStBtn.textContent = "Exit Studio";
      applySavedStudioLayout();
    }
    setStudioTab("crop");
  }
  document.getElementById("cropLayer").classList.toggle("active", state.edit.cropActive);
  updateTransformButtons();
  requestAnimationFrame(layoutCinemaVideo);
}
function resetCrop(){
  state.edit.x=0; state.edit.y=0; state.edit.w=1; state.edit.h=1; state.edit.cropActive=false; state.edit.cropPreview=false;
  document.getElementById("cropLayer").classList.remove("active");
  document.getElementById("cropPreviewBadge").classList.remove("open");
  updateTransformButtons();
  layoutCinemaVideo();
}
function applyCropPreset(ratio){
  state.edit.cropPreview=false;
  document.getElementById("cropPreviewBadge").classList.remove("open");
  if(!state.edit.cropActive){
    state.edit.cropActive=true;
    document.getElementById("cropLayer").classList.add("active");
    document.getElementById("vidAspectSelect").value="auto";
    document.getElementById("vidFitSelect").value="contain";
  }
  const { oriW, oriH } = getOrientedVideoDims();
  if(!ratio){ updateTransformButtons(); layoutCinemaVideo(); return; }
  const srcRatio = oriW / oriH;
  let w=0.82, h=(w * srcRatio) / ratio;
  if(h > 0.88){ h=0.88; w=(h * ratio) / srcRatio; }
  state.edit.w=w; state.edit.h=h; state.edit.x=(1-w)/2; state.edit.y=(1-h)/2;
  updateTransformButtons();
  layoutCinemaVideo();
}
function updateCropBoxDOM(){
  const e=state.edit, r=document.getElementById("cropRect");
  r.style.left=(e.x*100)+"%"; r.style.top=(e.y*100)+"%"; r.style.width=(e.w*100)+"%"; r.style.height=(e.h*100)+"%";
  document.getElementById("csTop").style.cssText=`top:0;left:0;right:0;height:${e.y*100}%`;
  document.getElementById("csBot").style.cssText=`bottom:0;left:0;right:0;height:${(1-e.y-e.h)*100}%`;
  document.getElementById("csLeft").style.cssText=`top:${e.y*100}%;height:${e.h*100}%;left:0;width:${e.x*100}%`;
  document.getElementById("csRight").style.cssText=`top:${e.y*100}%;height:${e.h*100}%;right:0;width:${(1-e.x-e.w)*100}%`;
  const { oriW, oriH } = getOrientedVideoDims();
  const pw=Math.round(oriW*e.w), ph=Math.round(oriH*e.h);
  document.getElementById("cropReadout").textContent=`Out: ${pw} × ${ph} px`;
}
(()=>{
  const layer=document.getElementById("cropLayer"), rect=document.getElementById("cropRect");
  layer.onmousedown=(ev)=>{
    ev.stopPropagation();
    const h = ev.target?.dataset?.h || (ev.target===rect || ev.target.parentElement===rect ? "move" : "");
    if(!h) return;
    const box=layer.getBoundingClientRect(), orig=Object.assign({},state.edit), sx=ev.clientX, sy=ev.clientY;
    const mm=(m)=>{
      const dx=(m.clientX-sx)/box.width, dy=(m.clientY-sy)/box.height;
      let {x,y,w,h:ch}=orig;
      if(h==="move"){ x=Math.max(0,Math.min(1-w,orig.x+dx)); y=Math.max(0,Math.min(1-ch,orig.y+dy)); }
      else{
        if(h.includes("w")){ const nx=Math.max(0,Math.min(orig.x+orig.w-0.06,orig.x+dx)); w=orig.x+orig.w-nx; x=nx; }
        if(h.includes("e")){ w=Math.max(0.06,Math.min(1-orig.x,orig.w+dx)); }
        if(h.includes("n")){ const ny=Math.max(0,Math.min(orig.y+orig.h-0.06,orig.y+dy)); ch=orig.y+orig.h-ny; y=ny; }
        if(h.includes("s")){ ch=Math.max(0.06,Math.min(1-orig.y,orig.h+dy)); }
      }
      state.edit.x=x; state.edit.y=y; state.edit.w=w; state.edit.h=ch;
      updateCropBoxDOM();
    };
    const mu=()=>{ window.removeEventListener("mousemove",mm); window.removeEventListener("mouseup",mu); };
    window.addEventListener("mousemove",mm); window.addEventListener("mouseup",mu);
  };
})();

function cycleRotate(){ state.edit.rotate=(state.edit.rotate+90)%360; updateTransformButtons(); layoutCinemaVideo(); }
function toggleTransformFlag(k){ state.edit[k]=!state.edit[k]; updateTransformButtons(); layoutCinemaVideo(); }
function updateTransformButtons(){
  const e=state.edit;
  document.getElementById("rotBtn").textContent=`Rot: ${e.rotate}°`;
  const hr=document.getElementById("hudRotBtn"); if(hr) hr.textContent=`Rot ${e.rotate}°`;
  document.getElementById("flipHBtn").style.borderColor=e.flipH?"var(--primary)":"var(--border)";
  document.getElementById("flipVBtn").style.borderColor=e.flipV?"var(--primary)":"var(--border)";
  document.getElementById("muteOutBtn").textContent="Mute Audio: "+(e.muteOut?"Yes":"No");
  document.getElementById("cropTopBtn").textContent = e.cropActive ? "Crop Box: ON" : "Crop Box (C)";
  document.getElementById("cropToggleBtn").textContent = e.cropActive ? "Hide Crop Box" : "Enable Crop Box";
  const pb=document.getElementById("cropPreviewBtn"), spb=document.getElementById("studioCropPreviewBtn");
  if(pb){ pb.textContent=e.cropPreview?"Edit Crop (P)":"Preview Crop (P)"; pb.style.borderColor=e.cropPreview?"var(--primary)":"var(--border)"; pb.style.color=e.cropPreview?"var(--primary)":""; }
  if(spb){ spb.textContent=e.cropPreview?"Edit Handles (P)":"Preview Cropped (P)"; spb.style.borderColor=e.cropPreview?"var(--primary)":"var(--border)"; spb.style.color=e.cropPreview?"var(--primary)":""; }
}
window.addEventListener("resize", ()=>{ if(document.getElementById("videoOverlay").classList.contains("open")) layoutCinemaVideo(); });

async function takeVideoSnapshot(){
  try{
    const fHost=state.activeFileHostId || state.activeHostId;
    const res=await hostApi(fHost,"/api/video/snapshot",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({path:state.activeFile.path, ms:Math.round(currentAbsVideoSec()*1000)})});
    showToast("Saved snapshot: "+res.name);
    if(fHost===state.activeHostId && state.currentPath) await loadFolder(state.currentPath);
    if(state.split.open && fHost===state.split.hostId && state.split.currentPath) await loadSplitFolder(state.split.currentPath);
  }catch(e){showToast("Snapshot failed: "+e.message)}
}

function toLegacyPreTransformCrop(c, rot, flipH, flipV){
  let {x, y, w, h} = c;
  if(flipV) y = Math.max(0, 1 - y - h);
  if(flipH) x = Math.max(0, 1 - x - w);
  const r = ((rot % 360) + 360) % 360;
  if(r === 90){
    return { x: y, y: Math.max(0, 1 - x - w), w: h, h: w };
  }else if(r === 180){
    return { x: Math.max(0, 1 - x - w), y: Math.max(0, 1 - y - h), w, h };
  }else if(r === 270){
    return { x: Math.max(0, 1 - y - h), y: x, w: h, h: w };
  }
  return { x, y, w, h };
}

function applyStudioColorPreset(name){
  const presets = {
    original: [0, 1.0, 1.0, 0.0],
    brighten: [0.16, 1.06, 1.08, 0.0],
    vivid:    [0.04, 1.16, 1.35, 0.2],
    punch:    [0.02, 1.28, 1.18, 0.3],
    moody:    [-0.12, 1.18, 0.80, 0.1],
    bw:       [0.0, 1.20, 0.0, 0.1]
  };
  const p = presets[name] || presets.original;
  const b=document.getElementById("editBrightness"), c=document.getElementById("editContrast"), s=document.getElementById("editSaturation"), sh=document.getElementById("editSharpen");
  if(b) b.value=String(p[0]); if(c) c.value=String(p[1]); if(s) s.value=String(p[2]); if(sh) sh.value=String(p[3]);
  applyLiveColorPreview();
}
function applyLiveColorPreview(){
  const bri = Number(document.getElementById("editBrightness")?.value || 0);
  const con = Number(document.getElementById("editContrast")?.value || 1);
  const sat = Number(document.getElementById("editSaturation")?.value || 1);
  const cas = Number(document.getElementById("editSharpen")?.value || 0);
  const bv = document.getElementById("editBrightVal");
  const cv = document.getElementById("editContrastVal");
  const sv = document.getElementById("editSatVal");
  const av = document.getElementById("editSharpenVal");
  const pct = Math.round(bri * 100);
  if(bv) bv.textContent = (pct > 0 ? "+" : "") + pct + "%";
  if(cv) cv.textContent = con.toFixed(2) + "x";
  if(sv) sv.textContent = sat.toFixed(2) + "x";
  if(av) av.textContent = cas.toFixed(1);

  const v = document.getElementById("vidEl");
  if(v){
    const isNeutral = Math.abs(bri) < 0.001 && Math.abs(con - 1) < 0.001 && Math.abs(sat - 1) < 0.001;
    // Exact 1:1 GPU CSS filter matching FFmpeg format=rgb24,lutrgb,colorchannelmixer
    const bMult = Math.max(0.05, 1.0 + bri);
    v.style.filter = isNeutral ? "" : `brightness(${bMult.toFixed(4)}) contrast(${con.toFixed(4)}) saturate(${sat.toFixed(4)})`;
  }
}
function resetColorStudio(){
  const b=document.getElementById("editBrightness"), c=document.getElementById("editContrast"), s=document.getElementById("editSaturation"), sh=document.getElementById("editSharpen");
  if(b) b.value="0"; if(c) c.value="1"; if(s) s.value="1"; if(sh) sh.value="0";
  applyLiveColorPreview();
}

async function queueExtractAudio(item, hostId="", fromStudio=false){
  if(!item) return;
  const hid = hostId || state.activeHostId;
  const startMs = fromStudio ? Math.round(parseFloat(document.getElementById("inRange").value)*1000) : 0;
  const endMs = fromStudio ? Math.round(parseFloat(document.getElementById("outRange").value)*1000) : 0;
  const normalize = fromStudio ? !!document.getElementById("editNormAudio")?.checked : false;
  const execTarget = fromStudio ? (document.getElementById("studioExecTarget")?.value || "local") : "local";
  const format = fromStudio ? (document.getElementById("editAudioFmt")?.value || "mp3") : "mp3";
  try{
    await enqueueJobs("extract_audio", {hostId:hid, execTarget, path:item.path, format, bitrateKbps:192, normalize, startMs, endMs}, true);
    showToast(`Queued ${format.toUpperCase()} extraction -> check Info Queue`);
  }catch(e){showToast("Queue failed: "+e.message)}
}
async function queueExportGif(item, hostId="", fromStudio=false){
  if(!item) return;
  const hid = hostId || state.activeHostId;
  const e = state.edit;
  const cropPayload = fromStudio && (e.cropActive || e.x>0.005 || e.y>0.005 || e.w<0.995 || e.h<0.995) ? {x:e.x, y:e.y, w:e.w, h:e.h} : null;
  const startMs = fromStudio ? Math.round(parseFloat(document.getElementById("inRange").value)*1000) : 0;
  const endMs = fromStudio ? Math.round(parseFloat(document.getElementById("outRange").value)*1000) : 0;
  const speed = fromStudio ? (Number(document.getElementById("editOutSpeed")?.value)||1.0) : 1.0;
  const execTarget = fromStudio ? (document.getElementById("studioExecTarget")?.value || "local") : "local";
  try{
    await enqueueJobs("gif", {hostId:hid, execTarget, path:item.path, startMs, endMs, fps:15, width:640, crop:cropPayload, rotate:fromStudio?e.rotate:0, flipH:fromStudio?e.flipH:false, flipV:fromStudio?e.flipV:false, speed}, true);
    showToast("Queued GIF export -> check Info Queue");
  }catch(e){showToast("Queue failed: "+e.message)}
}
async function mergeSelectedVideos(){
  const vids = getSelectedFiles().filter(f=>f.mediaType==="video");
  if(vids.length < 2){ showToast("Select at least 2 videos to merge"); return; }
  const outName = await dvPrompt(`Merge ${vids.length} selected videos into filename:`, "Merged_Video.mp4", "Merge");
  if(!outName) return;
  try{
    await enqueueJobs("merge", {
      hostId: state.activeHostId,
      execTarget: "local",
      paths: vids.map(v=>v.path),
      outDir: state.currentPath || "",
      outputName: outName.trim(),
      crf: 20,
      title: `Merge ${vids.length} Videos -> ${outName.trim()}`
    }, true);
    clearSelection();
    showToast(`Merging ${vids.length} videos -> check Info Queue for live progress`);
  }catch(e){showToast("Merge failed: "+e.message)}
}

async function executeStudioEdit(queueOnly=false){
  if(!state.activeFile || state._submittingJob) return;
  const btn=document.getElementById("exportEditBtn"), qBtn=document.getElementById("studioQueueBtn");
  const fHost = state.activeFileHostId || state.activeHostId;
  const execTarget = document.getElementById("studioExecTarget")?.value || "local";
  state._submittingJob = true;
  if(btn){ btn.disabled=true; if(!queueOnly) btn.textContent="Rendering..."; }
  if(qBtn){ qBtn.disabled=true; }
  const e=state.edit;
  let cropPayload = (e.cropActive || e.x>0.005 || e.y>0.005 || e.w<0.995 || e.h<0.995) ? {x:e.x, y:e.y, w:e.w, h:e.h} : null;
  try{
    const isLocalOrSupportsEdit = fHost===state.localHostId || state.hosts.find(h=>h.hostId===fHost)?.os==="Windows";
    if(cropPayload && isLocalOrSupportsEdit){
      try{
        const ping = await hostApi(fHost, "/api/ping", {silent:true});
        if(ping?.videoEditOrder !== "transform_first"){
          cropPayload = toLegacyPreTransformCrop(cropPayload, e.rotate, e.flipH, e.flipV);
        }
      }catch(_){
        if(fHost !== state.localHostId){
          cropPayload = toLegacyPreTransformCrop(cropPayload, e.rotate, e.flipH, e.flipV);
        }
      }
    }
    const hasCustomTrim = !!state.userEditedTrim;
    const payload = {
      hostId: fHost,
      execTarget,
      path: state.activeFile.path,
      startMs: hasCustomTrim ? Math.round(parseFloat(document.getElementById("inRange").value)*1000) : 0,
      endMs: hasCustomTrim ? Math.round(parseFloat(document.getElementById("outRange").value)*1000) : 0,
      segments: hasCustomTrim ? (state.edit.segments||[]).map(s=>({
        startMs: Math.round((s.start||0)*1000),
        endMs: Math.round((s.end||0)*1000)
      })) : [],
      crop: cropPayload,
      rotate: e.rotate,
      flipH: e.flipH,
      flipV: e.flipV,
      muteAudio: e.muteOut,
      speed: Number(document.getElementById("editOutSpeed")?.value || 1.0),
      brightness: Number(document.getElementById("editBrightness")?.value || 0),
      contrast: Number(document.getElementById("editContrast")?.value || 1),
      saturation: Number(document.getElementById("editSaturation")?.value || 1),
      sharpen: Number(document.getElementById("editSharpen")?.value || 0),
      deband: !!document.getElementById("editDeband")?.checked,
      stabilize: !!document.getElementById("editStabilize")?.checked,
      normalizeAudio: !!document.getElementById("editNormAudio")?.checked,
      fadeSec: Number(document.getElementById("editFadeSec")?.value || 0),
      mode: document.getElementById("editQualityMode").value,
      crf: Number(document.getElementById("editCrf").value)||22,
      saveMode: document.getElementById("editSaveMode").value,
      saveToEditsFolder: !!document.getElementById("editToEditsFolder")?.checked || isEditsFolderEnabled(_parentDirOf(state.activeFile.path)),
      recycleOriginal: document.getElementById("editRecycle").checked
    };
    const saveOverwrite = payload.saveMode === "overwrite";
    if(!queueOnly && saveOverwrite){
      const v=document.getElementById("vidEl");
      if(v){ v.pause(); v.removeAttribute("src"); v.load(); }
    }
    const qRes = await enqueueJobs("edit", payload, true);
    if(queueOnly){
      showToast("Added edit to Info Queue!");
      if(btn) btn.disabled=false;
      if(qBtn){ qBtn.disabled=false; qBtn.textContent="+ Add to Queue"; }
      return;
    }
    state.activeStudioJobId = qRes.job.id;
    if(qBtn){ qBtn.textContent="Queued ✓"; qBtn.disabled=true; }
    const sBox = document.getElementById("studioProgressBox");
    if(sBox){
      sBox.style.display = "flex";
      document.getElementById("studioProgLabel").textContent = "Starting render...";
      document.getElementById("studioProgFill").style.width = "3%";
      document.getElementById("studioProgPct").textContent = "3%";
    }
    showToast("Rendering in background — tracked in Info Queue!");
  }catch(err){
    showToast("Edit failed: "+err.message);
    if(btn){ btn.disabled=false; btn.textContent="Render & Save Edit"; }
    if(qBtn){ qBtn.disabled=false; qBtn.textContent="+ Add to Queue"; }
  }finally{
    state._submittingJob = false;
  }
}

function closeVideoOverlay(){
  if(state._sbLoadTimer){clearTimeout(state._sbLoadTimer);state._sbLoadTimer=null;}
  clearCinemaHudIdle();
  hideScrubPreviewOverlay();
  state.draggingSeek = false;
  state._wheelScrubbing = false;
  state._hudHovering = false;
  state._vidOpenSeq=(state._vidOpenSeq||0)+1;
  if(state._winFullscreen && window.pywebview?.api?.toggle_fullscreen){
    state._winFullscreen = false;
    window.pywebview.api.toggle_fullscreen();
  }
  const sbRow=document.getElementById("sbCells");if(sbRow)sbRow.innerHTML="";
  const v=document.getElementById("vidEl");v.pause();v.removeAttribute("src");v.load();
  document.getElementById("vidFill").style.width="0%";
  document.getElementById("vidBuf").style.width="0%";
  const ov=document.getElementById("videoOverlay");
  ov.classList.remove("fullscreen-all","hud-idle","studio-open");
  closeOverlay("videoOverlay");
}
function stepVideo(delta){
  const fHost=state.activeFileHostId || state.activeHostId;
  const srcList=(state.split.open && fHost===state.split.hostId && state.split.files.some(x=>x.path===state.activeFile?.path)) ? state.split.files : state.files;
  const list=srcList.filter(f=>f.mediaType==="video"), i=list.findIndex(f=>f.path===state.activeFile?.path);
  if(i>=0&&list[i+delta]) openVideoOverlay(list[i+delta], false, fHost);
}

state.imgEdit = { x:0, y:0, w:1, h:1, cropActive:false, previewCrop:false, aspect:0, rotate:0, flipH:false, flipV:false };

function openImageOverlay(f, hostOverride="", openStudio=false){
  const fHost=hostOverride || state.activeFileHostId || state.activeHostId;
  state.activeFile=f; state.activeFileHostId=fHost;
  state.imgEdit = { x:0, y:0, w:1, h:1, cropActive:false, previewCrop:false, aspect:0, rotate:0, flipH:false, flipV:false };
  const img=document.getElementById("imgEl");
  img.style.filter=""; img.style.transform=""; img.style.clipPath="";
  document.getElementById("imgTitle").textContent=f.name;
  document.getElementById("imgTitle").title=f.path||f.name;
  const imgParent = _parentDirOf(f.path || "");
  document.getElementById("imgDimBadge").textContent=imgParent ? `📁 ${imgParent}` : "";
  document.getElementById("imgDimBadge").title=f.path||"";
  document.getElementById("imgCropLayer").classList.remove("active");
  document.getElementById("imgCropTopBtn").textContent="Crop Box";
  document.getElementById("imgCropToggleBtn").textContent="Enable Crop Box";
  document.getElementById("imgPreviewCropBtn").textContent="Preview Crop";
  document.getElementById("imgCropPrevBtn").textContent="Preview Cropped";
  document.getElementById("imgStudioDrawer").classList.toggle("open", !!openStudio);
  document.getElementById("imgToEditsFolder").checked = isEditsFolderEnabled(_parentDirOf(f.path));
  document.getElementById("imgRecycle").checked = !!prefs.recycleDefault;
  resetImgColorStudio();
  updateImgTransformButtons();
  img.src=hostMediaUrl(fHost,"/api/image",{path:f.path, v:Date.now()});
  document.getElementById("imageOverlay").classList.add("open");
}
function onImgStudioLoaded(){
  const img=document.getElementById("imgEl");
  if(!img) return;
  const nw=img.naturalWidth||0, nh=img.naturalHeight||0;
  const imgParent = _parentDirOf(state.activeFile?.path || "");
  if(nw>0 && nh>0) document.getElementById("imgDimBadge").textContent=`${nw} × ${nh}${imgParent?` • 📁 ${imgParent}`:""}`;
  layoutCinemaImg();
  updateImgOutSizeBadge();
}
function layoutCinemaImg(){
  const wrap=document.getElementById("imgCinemaWrap"), img=document.getElementById("imgEl"), layer=document.getElementById("imgCropLayer");
  if(!wrap||!img||!layer) return;
  const wr=wrap.getBoundingClientRect();
  const r=img.getBoundingClientRect();
  if(r.width<=0||r.height<=0) return;
  layer.style.left=(r.left - wr.left)+"px";
  layer.style.top=(r.top - wr.top)+"px";
  layer.style.width=r.width+"px";
  layer.style.height=r.height+"px";
  renderImgCropBox();
}
function renderImgCropBox(){
  const e=state.imgEdit, box=document.getElementById("imgCropBox"), tag=document.getElementById("imgCropDimTag");
  if(!box||!e) return;
  box.style.left=(e.x*100)+"%"; box.style.top=(e.y*100)+"%";
  box.style.width=(e.w*100)+"%"; box.style.height=(e.h*100)+"%";
  if(tag) tag.textContent=`${Math.round(e.w*100)}% × ${Math.round(e.h*100)}%`;
  updateImgOutSizeBadge();
}
function updateImgOutSizeBadge(){
  const img=document.getElementById("imgEl"), b=document.getElementById("imgOutSizeBadge"), e=state.imgEdit;
  if(!img||!b||!img.naturalWidth) return;
  const rot90 = (e.rotate===90 || e.rotate===270);
  const bw = rot90 ? img.naturalHeight : img.naturalWidth;
  const bh = rot90 ? img.naturalWidth : img.naturalHeight;
  const ow = Math.max(2, Math.round(bw * e.w));
  const oh = Math.max(2, Math.round(bh * e.h));
  b.textContent = `Out: ${ow} × ${oh}`;
}
function toggleImgStudioDrawer(){
  document.getElementById("imgStudioDrawer").classList.toggle("open");
  requestAnimationFrame(layoutCinemaImg);
}
function toggleImgCropBox(){
  state.imgEdit.cropActive = !state.imgEdit.cropActive;
  if(state.imgEdit.cropActive && state.imgEdit.previewCrop) toggleImgCropPreview();
  document.getElementById("imgCropLayer").classList.toggle("active", state.imgEdit.cropActive);
  document.getElementById("imgCropTopBtn").textContent = state.imgEdit.cropActive ? "Crop Box ✓" : "Crop Box";
  document.getElementById("imgCropToggleBtn").textContent = state.imgEdit.cropActive ? "Hide Crop Box" : "Enable Crop Box";
  requestAnimationFrame(layoutCinemaImg);
}
function toggleImgCropPreview(){
  state.imgEdit.previewCrop = !state.imgEdit.previewCrop;
  if(state.imgEdit.previewCrop && state.imgEdit.cropActive){
    state.imgEdit.cropActive = false;
    document.getElementById("imgCropLayer").classList.remove("active");
    document.getElementById("imgCropTopBtn").textContent="Crop Box";
    document.getElementById("imgCropToggleBtn").textContent="Enable Crop Box";
  }
  document.getElementById("imgPreviewCropBtn").textContent = state.imgEdit.previewCrop ? "Preview Crop ✓" : "Preview Crop";
  document.getElementById("imgCropPrevBtn").textContent = state.imgEdit.previewCrop ? "Exit Crop Preview" : "Preview Cropped";
  applyImgPreviewTransform();
}
function applyImgCropPreset(ar){
  state.imgEdit.aspect=ar;
  if(!state.imgEdit.cropActive) toggleImgCropBox();
  if(!ar){ state.imgEdit.x=0.05; state.imgEdit.y=0.05; state.imgEdit.w=0.9; state.imgEdit.h=0.9; }
  else{
    const layer=document.getElementById("imgCropLayer").getBoundingClientRect();
    const lw=Math.max(1, layer.width), lh=Math.max(1, layer.height);
    let pw=lw*0.85, ph=pw/ar;
    if(ph>lh*0.85){ ph=lh*0.85; pw=ph*ar; }
    state.imgEdit.w=Math.min(1, pw/lw); state.imgEdit.h=Math.min(1, ph/lh);
    state.imgEdit.x=(1-state.imgEdit.w)/2; state.imgEdit.y=(1-state.imgEdit.h)/2;
  }
  renderImgCropBox();
}
function resetImgCrop(){
  state.imgEdit.x=0; state.imgEdit.y=0; state.imgEdit.w=1; state.imgEdit.h=1; state.imgEdit.aspect=0;
  if(state.imgEdit.previewCrop) toggleImgCropPreview();
  renderImgCropBox();
}
function cycleImgRotate(){ state.imgEdit.rotate=(state.imgEdit.rotate+90)%360; updateImgTransformButtons(); }
function toggleImgFlip(k){ state.imgEdit[k]=!state.imgEdit[k]; updateImgTransformButtons(); }
function updateImgTransformButtons(){
  const e=state.imgEdit;
  document.getElementById("imgRotBtn").textContent=`Rot: ${e.rotate}°`;
  document.getElementById("imgFlipHBtn").textContent=e.flipH?"Flip H ✓":"Flip H";
  document.getElementById("imgFlipVBtn").textContent=e.flipV?"Flip V ✓":"Flip V";
  applyImgPreviewTransform();
  updateImgOutSizeBadge();
}
function applyImgPreviewTransform(){
  const img=document.getElementById("imgEl"), e=state.imgEdit;
  if(!img) return;
  const sx = e.flipH ? -1 : 1, sy = e.flipV ? -1 : 1;
  let tf = `rotate(${e.rotate}deg) scale(${sx}, ${sy})`;
  if(e.previewCrop && (e.x>0.002||e.y>0.002||e.w<0.998||e.h<0.998)){
    const scale = Math.min(1/Math.max(0.05,e.w), 1/Math.max(0.05,e.h));
    const cx = (e.x + e.w/2 - 0.5)*100, cy = (e.y + e.h/2 - 0.5)*100;
    tf = `scale(${scale.toFixed(3)}) translate(${(-cx).toFixed(2)}%, ${(-cy).toFixed(2)}%) ` + tf;
    const t = (e.y*100).toFixed(2)+"%", r=((1-e.x-e.w)*100).toFixed(2)+"%", b=((1-e.y-e.h)*100).toFixed(2)+"%", l=(e.x*100).toFixed(2)+"%";
    img.style.clipPath = `inset(${t} ${r} ${b} ${l})`;
  }else{
    img.style.clipPath = "";
  }
  img.style.transform = tf;
  requestAnimationFrame(()=>{
    const wrap=document.getElementById("imgCinemaWrap"), layer=document.getElementById("imgCropLayer");
    if(!wrap||!layer) return;
    const wr=wrap.getBoundingClientRect(), rr=img.getBoundingClientRect();
    if(rr.width>0&&rr.height>0){
      layer.style.left=(rr.left-wr.left)+"px"; layer.style.top=(rr.top-wr.top)+"px";
      layer.style.width=rr.width+"px"; layer.style.height=rr.height+"px";
    }
  });
}
function applyImgColorPreview(){
  const bri=Number(document.getElementById("imgEditBright")?.value||0);
  const con=Number(document.getElementById("imgEditContrast")?.value||1);
  const sat=Number(document.getElementById("imgEditSat")?.value||1);
  const shp=Number(document.getElementById("imgEditSharpen")?.value||0);
  const bv=document.getElementById("imgEditBrightVal"), cv=document.getElementById("imgEditContrastVal"), sv=document.getElementById("imgEditSatVal"), av=document.getElementById("imgEditSharpenVal");
  if(bv) bv.textContent=(bri>=0?"+":"")+bri.toFixed(2);
  if(cv) cv.textContent=con.toFixed(2)+"x";
  if(sv) sv.textContent=sat.toFixed(2)+"x";
  if(av) av.textContent=shp.toFixed(1);
  const img=document.getElementById("imgEl");
  if(img){
    const neutral = Math.abs(bri)<0.005 && Math.abs(con-1)<0.005 && Math.abs(sat-1)<0.005;
    img.style.filter = neutral ? "" : `brightness(${Math.max(0.05,1+bri).toFixed(2)}) contrast(${con.toFixed(2)}) saturate(${sat.toFixed(2)})`;
  }
}
function resetImgColorStudio(){
  const b=document.getElementById("imgEditBright"), c=document.getElementById("imgEditContrast"), s=document.getElementById("imgEditSat"), sh=document.getElementById("imgEditSharpen");
  if(b) b.value="0"; if(c) c.value="1"; if(s) s.value="1"; if(sh) sh.value="0";
  applyImgColorPreview();
}
(function wireImgCropBox(){
  let drag=null;
  const layer=document.getElementById("imgCropLayer"), box=document.getElementById("imgCropBox");
  if(!layer||!box) return;
  box.addEventListener("pointerdown",(ev)=>{
    if(!state.imgEdit.cropActive) return;
    ev.preventDefault(); ev.stopPropagation();
    const dir=ev.target?.dataset?.dir||"move";
    const r=layer.getBoundingClientRect();
    drag={dir, sx:ev.clientX, sy:ev.clientY, rw:Math.max(1,r.width), rh:Math.max(1,r.height), init:{...state.imgEdit}};
    box.setPointerCapture?.(ev.pointerId);
  });
  window.addEventListener("pointermove",(ev)=>{
    if(!drag) return;
    const dx=(ev.clientX-drag.sx)/drag.rw, dy=(ev.clientY-drag.sy)/drag.rh;
    let {x,y,w,h}=drag.init;
    if(drag.dir==="move"){ x=Math.max(0,Math.min(1-w,x+dx)); y=Math.max(0,Math.min(1-h,y+dy)); }
    else{
      if(drag.dir.includes("l")){ const nx=Math.max(0,Math.min(x+w-0.04,x+dx)); w=w+(x-nx); x=nx; }
      if(drag.dir.includes("r")){ w=Math.max(0.04,Math.min(1-x,w+dx)); }
      if(drag.dir.includes("t")){ const ny=Math.max(0,Math.min(y+h-0.04,y+dy)); h=h+(y-ny); y=ny; }
      if(drag.dir.includes("b")){ h=Math.max(0.04,Math.min(1-y,h+dy)); }
    }
    state.imgEdit.x=x; state.imgEdit.y=y; state.imgEdit.w=w; state.imgEdit.h=h;
    renderImgCropBox();
  });
  window.addEventListener("pointerup",()=>{ drag=null; });
})();
async function executeImgStudioEdit(queueOnly=false){
  if(!state.activeFile || state._submittingJob) return;
  const fHost = state.activeFileHostId || state.activeHostId;
  const e = state.imgEdit;
  const cropPayload = (e.cropActive || e.x>0.005 || e.y>0.005 || e.w<0.995 || e.h<0.995) ? {x:e.x, y:e.y, w:e.w, h:e.h} : null;
  const payload = {
    hostId: fHost,
    execTarget: "local",
    path: state.activeFile.path,
    crop: cropPayload,
    rotate: e.rotate,
    flipH: e.flipH,
    flipV: e.flipV,
    brightness: Number(document.getElementById("imgEditBright")?.value||0),
    contrast: Number(document.getElementById("imgEditContrast")?.value||1),
    saturation: Number(document.getElementById("imgEditSat")?.value||1),
    sharpen: Number(document.getElementById("imgEditSharpen")?.value||0),
    format: document.getElementById("imgOutFormat")?.value||"orig",
    quality: Number(document.getElementById("imgOutQuality")?.value||94),
    saveMode: document.getElementById("imgSaveMode")?.value||"copy",
    saveToEditsFolder: !!document.getElementById("imgToEditsFolder")?.checked,
    recycleOriginal: !!document.getElementById("imgRecycle")?.checked,
  };
  const btn=document.getElementById("imgExportBtn");
  if(btn && !queueOnly){ btn.disabled=true; btn.textContent="Saving..."; }
  try{
    await enqueueJobs("image_edit", payload, true);
    showToast(queueOnly ? "Added Pic Edit to Info Queue!" : "Rendering Pic Edit -> check Info Queue");
  }catch(err){ showToast("Pic edit failed: "+err.message); }
  finally{ if(btn){ btn.disabled=false; btn.textContent="Render & Save Pic"; } }
}
function stepImage(delta){
  const fHost=state.activeFileHostId || state.activeHostId;
  const srcList=(state.split.open && fHost===state.split.hostId && state.split.files.some(x=>x.path===state.activeFile?.path)) ? state.split.files : state.files;
  const list=srcList.filter(f=>f.mediaType==="image"), i=list.findIndex(f=>f.path===state.activeFile?.path);
  if(i>=0&&list[i+delta]) openImageOverlay(list[i+delta], fHost);
}
function openDocOverlay(f,html,hostOverride=""){
  const fHost=hostOverride || state.activeFileHostId || state.activeHostId;
  state.activeFile=f; state.activeFileHostId=fHost;
  document.getElementById("docTitle").textContent=f.name;
  const dl=document.getElementById("docDl");
  dl.href=hostMediaUrl(fHost,"/api/stream",{path:f.path}); dl.download=f.name;
  document.getElementById("docBody").innerHTML=html;
  document.getElementById("docOverlay").classList.add("open");
}
function closeDocOverlay(){document.getElementById("docBody").innerHTML="";closeOverlay("docOverlay")}
function closeOverlay(id){document.getElementById(id).classList.remove("open")}
function openDialog(id){const el=document.getElementById(id);if(el)el.classList.add("open")}
function closeDialog(id){const el=document.getElementById(id);if(el)el.classList.remove("open")}

function _openDvDialog({title="Confirm", message="", defaultValue=null, okText="OK", danger=false}){
  return new Promise(resolve=>{
    const bg=document.getElementById("dvDialogModal");
    const tEl=document.getElementById("dvDlgTitle");
    const mEl=document.getElementById("dvDlgMsg");
    const inEl=document.getElementById("dvDlgInput");
    const okBtn=document.getElementById("dvDlgOkBtn");
    const cancelBtn=document.getElementById("dvDlgCancelBtn");
    const closeBtn=document.getElementById("dvDlgCloseBtn");
    const isPrompt = defaultValue !== null;
    tEl.textContent = title;
    mEl.textContent = message;
    mEl.style.display = message ? "" : "none";
    inEl.style.display = isPrompt ? "" : "none";
    inEl.value = isPrompt ? String(defaultValue) : "";
    okBtn.textContent = okText;
    okBtn.className = "pill-btn " + (danger ? "danger" : "primary");

    const finish = (val)=>{
      bg.classList.remove("open");
      bg.onclick = null;
      okBtn.onclick = null;
      cancelBtn.onclick = null;
      closeBtn.onclick = null;
      window.removeEventListener("keydown", onKey, true);
      resolve(val);
    };
    const onKey = (e)=>{
      if(!bg.classList.contains("open")) return;
      if(e.key === "Escape"){ e.preventDefault(); e.stopPropagation(); finish(isPrompt ? null : false); }
      else if(e.key === "Enter"){ e.preventDefault(); e.stopPropagation(); finish(isPrompt ? inEl.value.trim() : true); }
    };
    okBtn.onclick = ()=>finish(isPrompt ? inEl.value.trim() : true);
    cancelBtn.onclick = ()=>finish(isPrompt ? null : false);
    closeBtn.onclick = ()=>finish(isPrompt ? null : false);
    bg.onclick = (e)=>{ if(e.target === bg) finish(isPrompt ? null : false); };
    window.addEventListener("keydown", onKey, true);
    bg.classList.add("open");
    setTimeout(()=>{ if(isPrompt){ inEl.focus(); inEl.select(); } else okBtn.focus(); }, 20);
  });
}
function dvConfirm(message, {title="Confirm", okText="OK", danger=false}={}){
  return _openDvDialog({title, message, okText, danger});
}
function dvPrompt(title, defaultValue="", okText="Save"){
  return _openDvDialog({title, message:"", defaultValue:String(defaultValue??""), okText, danger:false});
}

async function deletePaths(paths, permanent=false, refreshSplit=false, hostOverride=""){
  const cleanPaths = Array.from(new Set((paths||[]).filter(Boolean)));
  if(!cleanPaths.length) return;
  const hid = hostOverride || state.activeHostId;
  const knownFiles = [...(state.files||[]), ...((state.split&&state.split.files)||[]), ...(state.focusedFile?[state.focusedFile]:[])];
  const sizeByPath = new Map(knownFiles.map(f=>[f.path, f.sizeBytes||0]));
  const totalBytes = cleanPaths.reduce((a,p)=>a+(sizeByPath.get(p)||0), 0);
  const sizeTxt = totalBytes > 0 ? ` (${fmt(totalBytes)})` : "";
  const freeTxt = totalBytes > 0 ? `\n\n${fmt(totalBytes)} will be freed.` : "";
  const msg = permanent
    ? `PERMANENTLY delete ${cleanPaths.length} item(s)${sizeTxt}?${freeTxt}\n\nThis bypasses Recycle Bin and cannot be undone.`
    : `Move ${cleanPaths.length} item(s)${sizeTxt} to Recycle Bin?${freeTxt}`;
  const confirmed = await dvConfirm(msg, {
    title: permanent ? "Permanent Delete" : "Move to Recycle Bin",
    okText: permanent ? "Delete Forever" : "Move to Recycle Bin",
    danger: permanent
  });
  if(!confirmed) return;

  if(state.activeFile && cleanPaths.includes(state.activeFile.path)){
    closeVideoOverlay();
    await new Promise(r=>setTimeout(r, 120));
  }else if(document.getElementById("videoOverlay").classList.contains("open")){
    const v=document.getElementById("vidEl"); v.pause();
  }

  try{
    const r=await hostApi(hid,"/api/file/delete",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({paths:cleanPaths,recycle:!permanent})});
    if((r.deletedCount||0)===0 && r.errors?.length){
      if(!permanent && await dvConfirm(`Recycle Bin failed (${r.errors[0]}).\n\nPERMANENTLY delete ${cleanPaths.length} item(s) instead?`, {title:"Permanent Delete", okText:"Delete Forever", danger:true})){
        return await deletePaths(cleanPaths, true, refreshSplit, hid);
      }
      showToast("Delete failed: " + r.errors[0]);
      return;
    }
    const errNote = r.errors?.length ? ` (${r.errors.length} skipped: ${r.errors[0]})` : "";
    showToast((permanent ? "Permanently deleted " : "Recycled ") + (r.deletedCount||0) + " item(s)" + errNote);
    clearSelection();
    if(state.currentPath && hid===state.activeHostId) await loadFolder(state.currentPath);
    if(state.split.open && state.split.currentPath && (refreshSplit || hid===state.split.hostId)) await loadSplitFolder(state.split.currentPath);
  }catch(e){ showToast("Delete error: " + e.message); }
}
async function deleteSingleOverlayFile(permanent=false){if(!state.activeFile)return;const p=state.activeFile.path;const fHost=state.activeFileHostId||state.activeHostId;closeVideoOverlay();closeDocOverlay();closeOverlay("imageOverlay");await deletePaths([p], permanent, fHost===state.split.hostId, fHost)}
async function renamePrompt(f, hostOverride=""){
  if(!f)return; const hid=hostOverride||state.activeHostId;
  const n=await dvPrompt("Rename File", f.name, "Rename");if(!n||n===f.name)return;
  await hostApi(hid,"/api/file/rename",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({path:f.path,newName:n})});
  if(hid===state.activeHostId && state.currentPath) await loadFolder(state.currentPath);
  if(state.split.open && hid===state.split.hostId && state.split.currentPath) await loadSplitFolder(state.split.currentPath);
}

/* External App Drag-Out (Dropbox/Explorer/Desktop) & Windows Clipboard (Ctrl+C) */
async function startNativeExternalDrag(ev, paths, hostOverride=""){
  if(ev){ ev.stopPropagation(); }
  const clean=Array.from(new Set((paths||[]).filter(Boolean)));
  const hid=hostOverride || state.activeHostId;
  if(!clean.length) return;
  try{
    showToast(hid===state.localHostId ? "Drag onto Dropbox, Explorer, or Desktop..." : `Preparing ${clean.length} file(s) from device...`);
    const prep = await sysFetch("/api/system/prepare-drag", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({hostId:hid, paths:clean})});
    const localPaths = prep.localPaths || [];
    if(window.pywebview?.api?.start_native_drag && localPaths.length){
      const started = await window.pywebview.api.start_native_drag(localPaths);
      if(started) return;
    }
    await copyFilesToWindowsClipboard(hid, clean);
  }catch(e){ showToast("Drag failed: " + e.message); }
}

async function copyFilesToWindowsClipboard(hostId, paths){
  const clean=Array.from(new Set((paths||[]).filter(Boolean)));
  if(!clean.length) return;
  try{
    const res = await sysFetch("/api/system/copy-files-clipboard", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({hostId: hostId || state.activeHostId, paths: clean})
    });
    showToast(`Copied ${res.count} file(s) to Windows Clipboard — press Ctrl+V in Dropbox or Explorer`);
  }catch(e){ showToast("Clipboard copy failed: " + e.message); }
}

/* Split Dual-Pane Browser (Full Gallery Parity) */
function toggleSplitView(){
  if(state.split.open) closeSplitView();
  else openInSplitView(state.activeHostId || state.localHostId, "");
}
function closeSplitView(){
  state.split.open=false;
  state.split.selected.clear();
  document.getElementById("splitPane").style.display="none";
  document.getElementById("splitPane").classList.remove("has-selection");
  document.getElementById("splitResizer").style.display="none";
  const btn=document.getElementById("splitToggleBtn");
  if(btn){ btn.classList.remove("primary"); btn.textContent="◫ Split View"; }
}
async function openInSplitView(hostId, path=""){
  const hid = hostId || state.activeHostId || state.localHostId;
  state.split.open = true;
  state.split.hostId = hid;
  state.split.selected.clear();
  state.split.lastSelectedIdx = -1;
  state.split.drives = [];
  state.split.quickFolders = [];
  const sp = document.getElementById("splitPane"), sr = document.getElementById("splitResizer");
  sp.style.display="flex"; sp.style.flex=`0 0 ${state.split.widthPx}px`;
  sr.style.display="flex";
  const btn=document.getElementById("splitToggleBtn");
  if(btn){ btn.classList.add("primary"); btn.textContent="◫ Close Split"; }
  const sel=document.getElementById("splitHostSelect");
  if(sel){
    sel.innerHTML="";
    state.hosts.forEach(h=>{
      const o=document.createElement("option");
      o.value=h.hostId; o.textContent=h.label||h.name; o.selected=(h.hostId===hid);
      sel.appendChild(o);
    });
  }
  const vBtn=document.getElementById("splitViewBtn");
  if(vBtn) vBtn.textContent = state.split.viewMode==="gallery" ? "Grid" : "List";
  const sSel=document.getElementById("splitSortSelect");
  if(sSel) sSel.value = state.split.sort;
  const sBox=document.getElementById("splitSearchBox");
  if(sBox) sBox.value = state.split.query || "";
  renderSplitFilters();
  updateSplitActionBar();
  try{
    const r=await hostApi(hid,"/api/roots");
    state.split.drives = r.drives || [];
    state.split.quickFolders = r.quickFolders || [];
    renderSplitRootsStrip();
    const target = path || (r.quickFolders?.find(q=>q.name==="Videos")?.path) || (r.drives&&r.drives[0]?.path) || (r.quickFolders&&r.quickFolders[0]?.path) || "";
    if(target) await loadSplitFolder(target);
  }catch(e){showToast("Split view error: "+e.message)}
}
function renderSplitRootsStrip(){
  const strip=document.getElementById("splitRootsStrip");
  if(!strip) return;
  strip.innerHTML="";
  state.split.drives.forEach(d=>{
    const b=document.createElement("button");
    b.className="chip"+(state.split.currentPath.startsWith(d.path)?" active":"");
    b.textContent=`💾 ${d.name} (${fmt(d.freeBytes)} free)`;
    b.onclick=()=>loadSplitFolder(d.path);
    wireDropTarget(b, state.split.hostId, d.path);
    strip.appendChild(b);
  });
  state.split.quickFolders.forEach(q=>{
    const b=document.createElement("button");
    b.className="chip"+(state.split.currentPath===q.path?" active":"");
    b.textContent=q.name;
    b.onclick=()=>loadSplitFolder(q.path);
    wireDropTarget(b, state.split.hostId, q.path);
    strip.appendChild(b);
  });
}
function renderSplitFilters(){
  const items=[["all","All"],["media","Media"],["video","Video"],["image","Images"],["audio","Audio"],["large","100MB+"]];
  const r=document.getElementById("splitFilterRow");
  if(!r) return;
  r.innerHTML="";
  items.forEach(([k,lbl])=>{
    const b=document.createElement("button");
    b.className="chip"+(state.split.filter===k?" active":"");
    b.style.padding="4px 8px"; b.style.fontSize="11px";
    b.textContent=lbl;
    b.onclick=()=>{
      state.split.filter=k;
      renderSplitFilters();
      resetBrowserScroll("splitBrowserArea");
      if(state.split.currentPath) loadSplitFolder(state.split.currentPath);
    };
    r.appendChild(b);
  });
}
function toggleSplitViewMode(){
  state.split.viewMode = state.split.viewMode==="gallery" ? "list" : "gallery";
  const btn=document.getElementById("splitViewBtn");
  if(btn) btn.textContent = state.split.viewMode==="gallery" ? "Grid" : "List";
  resetBrowserScroll("splitBrowserArea");
  renderSplitBrowser();
}
function changeSplitSort(v){
  state.split.sort=v;
  resetBrowserScroll("splitBrowserArea");
  if(state.split.currentPath) loadSplitFolder(state.split.currentPath);
}
function onSplitSearchInput(){
  clearTimeout(window._splitSt);
  window._splitSt=setTimeout(()=>{
    state.split.query = document.getElementById("splitSearchBox")?.value?.trim() || "";
    resetBrowserScroll("splitBrowserArea");
    if(state.split.currentPath) loadSplitFolder(state.split.currentPath);
  }, 240);
}
async function loadSplitFolder(path, opts={}){
  state.split.currentPath = path;
  state.split.selected.clear();
  state.split.lastSelectedIdx = -1;
  renderSplitRootsStrip();
  updateSplitActionBar();
  const [sortBy, order] = (state.split.sort || "size:desc").split(":");
  const q = document.getElementById("splitSearchBox")?.value?.trim() || state.split.query || "";
  const qs = new URLSearchParams({path, sort:sortBy, order, filter:state.split.filter || "all"});
  if(q) qs.set("q", q);
  const fetchOpts = opts.silent ? {silent:true} : {busyLabel:"Loading split folder..."};
  const d = await hostApi(state.split.hostId, "/api/list?" + qs.toString(), fetchOpts);
  state.split.folders = d.folders || [];
  state.split.files = d.files || [];
  state.split.parentPath = d.parentPath || "";
  document.getElementById("splitUpBtn").disabled = !state.split.parentPath;

  const cb=document.getElementById("splitCrumbs"); cb.innerHTML="";
  const sep=path.includes("\\")?"\\":"/"; const segs=path.split(/[\\/]+/).filter(Boolean);
  let acc=sep==="/"?"/":"";
  segs.forEach((seg,idx)=>{
    acc = sep==="\\" ? (idx===0?seg+"\\":acc+(acc.endsWith("\\")?"":"\\")+seg) : (acc==="/"?"/"+seg:acc+"/"+seg);
    const tgt=acc;
    const b=document.createElement("button"); b.className="crumb"+(idx===segs.length-1?" last":"");
    b.textContent=seg; b.onclick=()=>loadSplitFolder(tgt); cb.appendChild(b);
  });
  renderSplitBrowser();
  if(!opts.preserveScroll) resetBrowserScroll("splitBrowserArea");
}
function splitGoUp(){ if(state.split.parentPath) loadSplitFolder(state.split.parentPath); }
async function createSplitFolderHere(){
  if(!state.split.currentPath) return;
  const n=await dvPrompt("New Folder (Split View)","","Create"); if(!n) return;
  await hostApi(state.split.hostId,"/api/folder/create",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({parentDir:state.split.currentPath,name:n})});
  await loadSplitFolder(state.split.currentPath);
}
async function transferMainToSplit(move){
  const paths = state.selected.size>0 ? Array.from(state.selected) : (state.focusedFile ? [state.focusedFile.path] : []);
  if(!paths.length || !state.split.currentPath){ showToast("Select files in main pane first"); return; }
  await dropItemsInto(state.split.hostId, state.split.currentPath, {hostId:state.activeHostId, paths}, move);
}
async function transferSplitToMain(move){
  const paths = Array.from(state.split.selected);
  if(!paths.length || !state.currentPath){ showToast("Select files in Split View first"); return; }
  await dropItemsInto(state.activeHostId, state.currentPath, {hostId:state.split.hostId, paths}, move);
}
function handleSplitSelectClick(idx, path, shift){
  if(shift && state.split.lastSelectedIdx>=0 && state.split.files.length){
    const a=Math.min(state.split.lastSelectedIdx, idx), b=Math.max(state.split.lastSelectedIdx, idx);
    for(let i=a;i<=b;i++) state.split.selected.add(state.split.files[i].path);
  }else{
    if(state.split.selected.has(path)) state.split.selected.delete(path);
    else state.split.selected.add(path);
    state.split.lastSelectedIdx = idx;
  }
  updateSplitActionBar();
  renderSplitBrowser();
}
function selectAllSplitFiles(){ state.split.files.forEach(f=>state.split.selected.add(f.path)); updateSplitActionBar(); renderSplitBrowser(); }
function clearSplitSelection(){ state.split.selected.clear(); state.split.lastSelectedIdx=-1; updateSplitActionBar(); renderSplitBrowser(); }
function updateSplitActionBar(){
  const bar=document.getElementById("splitActionBar");
  const sp=document.getElementById("splitPane");
  if(sp) sp.classList.toggle("has-selection", state.split.selected.size>0);
  if(!bar) return;
  const n=state.split.selected.size;
  if(n>0){
    bar.innerHTML=`
      <strong style="font-size:11px;color:var(--primary)">${n} selected</strong>
      <button class="mini-btn" onclick="selectAllSplitFiles()">All</button>
      <button class="mini-btn" onclick="clearSplitSelection()">Clear</button>
      <span style="flex:1"></span>
      <button class="mini-btn" onclick="transferSplitToMain(false)" title="Copy selected split items into main folder">← Copy to Main</button>
      <button class="mini-btn" onclick="transferSplitToMain(true)" title="Move selected split items into main folder">← Move to Main</button>
      <button class="mini-btn" style="color:var(--danger)" onclick="deletePaths(Array.from(state.split.selected),false,true,state.split.hostId)">♻ Recycle</button>
    `;
  }else{
    bar.innerHTML=`
      <span style="font-size:11px;color:var(--muted)">${state.split.files.length} item(s)</span>
      <span style="flex:1"></span>
      <button class="mini-btn" onclick="transferMainToSplit(false)" title="Copy main-pane selected items here">Copy Main → Split</button>
      <button class="mini-btn" onclick="transferMainToSplit(true)" title="Move main-pane selected items here">Move Main → Split</button>
    `;
  }
}
function renderSplitBrowser(){
  const area=document.getElementById("splitBrowserArea");
  area.querySelectorAll("img").forEach(im=>{ try{ im.removeAttribute("src"); }catch{} });
  area.innerHTML="";
  updateSplitActionBar();
  wireDropTarget(area, state.split.hostId, state.split.currentPath);
  if(state.split.folders.length){
    const fs=document.createElement("div"); fs.className="chip-row"; fs.style.marginBottom="8px";
    state.split.folders.forEach(f=>{
      const c=document.createElement("button"); c.className="chip"; c.textContent=`📁 ${f.name} (${fmt(f.sizeBytes)})`;
      c.onclick=()=>loadSplitFolder(f.path);
      c.oncontextmenu=(ev)=>showCtxMenu(ev,{name:f.name,path:f.path,isDir:true},state.split.hostId);
      wireDropTarget(c, state.split.hostId, f.path);
      fs.appendChild(c);
    });
    area.appendChild(fs);
  }
  if(!state.split.files.length){
    const msg = state.split.folders.length ? "No files in this folder" : "Empty folder — drop files here to copy/move";
    area.insertAdjacentHTML("beforeend", `<div style="padding:36px;text-align:center;color:var(--muted)">${msg}</div>`);
    return;
  }
  const wrap=document.createElement("div");
  if(state.split.viewMode==="gallery"){
    wrap.className="grid auto";
    wrap.style.gridTemplateColumns="repeat(auto-fill,minmax(162px,1fr))";
  }else{
    wrap.className="list-col compact";
  }
  state.split.files.forEach((f, idx)=>{
    const sel=state.split.selected.has(f.path);
    const thumbUrl = f.mediaType==="video"
      ? hostMediaUrl(state.split.hostId,"/api/video/thumbnail",{path:f.path,w:480})
      : (f.mediaType==="image" ? hostMediaUrl(state.split.hostId,"/api/image",{path:f.path,w:480}) : "");
    const sbUrl = (f.mediaType==="video" && prefs.hoverStoryboard)
      ? hostMediaUrl(state.split.hostId,"/api/video/storyboard",{path:f.path,cols:5,rows:5}) : "";
    const el=document.createElement("div");
    el.className=(state.split.viewMode==="gallery"?"media-card":"list-row")+(sel?" selected":"");
    el.dataset.path=f.path;
    el.draggable=true;

    if(state.split.viewMode==="gallery"){
      const thHtml = thumbUrl ? `<img loading="lazy" decoding="async" src="${thumbUrl}" draggable="false"/>` : `<span style="color:var(--primary);font-weight:700;font-size:12px">${(f.extension||f.mediaType||"FILE").toUpperCase()}</span>`;
      const dur = (prefs.showDuration && f.meta?.durationMs) ? `<span class="badge">${fmtDur(f.meta.durationMs)}</span>` : "";
      const resTxt = prefs.showResolution ? fmtRes(f.meta?.width, f.meta?.height) : "";
      const resBadge = resTxt ? `<span class="badge tl">${resTxt}</span>` : "";
      const sbDiv = sbUrl ? `<div class="sb-loading"></div><div class="sb-hover"></div><div class="sb-bar"><div class="sb-bar-fill"></div></div><span class="sb-time"></span>` : "";
      const metaRight = prefs.showDates && f.modifiedMs ? fmtDateTime(f.modifiedMs) : (f.extension||"").toUpperCase();
      el.innerHTML=`<div class="sel-check" data-act="sel">${sel?"✓":""}</div><div class="thumb-wrap">${thHtml}${sbDiv}${resBadge}${dur}</div><div class="card-body"><div class="card-title" title="${escHtml(f.name)}">${escHtml(f.name)}</div><div class="card-meta"><span>${fmt(f.sizeBytes)}</span><span>${metaRight}</span></div><div class="card-actions"><button class="mini-btn" data-act="sel">${sel?"✓":"Select"}</button>${f.mediaType==="video"?`<button class="mini-btn" data-act="trim">Edit</button>`:""}<button class="mini-btn" data-act="move">Move</button><button class="mini-btn" data-act="more">•••</button></div></div>`;
      if(sbUrl) attachCardScrubber(el.querySelector(".thumb-wrap"), sbUrl, f.meta?.durationMs || 0, (ms)=>hostMediaUrl(state.split.hostId, "/api/video/frame", {path:f.path, ms, w:320}));
    }else{
      const thHtml = thumbUrl ? `<img class="list-thumb" loading="lazy" decoding="async" src="${thumbUrl}" draggable="false"/>` : `<div class="list-thumb">${(f.extension||"FILE").toUpperCase()}</div>`;
      const dtHtml = (prefs.showDates && f.modifiedMs) ? ` • ${fmtDateTime(f.modifiedMs)}` : "";
      el.innerHTML=`<div class="sel-check" data-act="sel">${sel?"✓":""}</div>${thHtml}<div style="flex:1;min-width:0"><div class="card-title">${escHtml(f.name)}</div><div style="font-size:10px;color:var(--muted)">${fmt(f.sizeBytes)} ${f.meta?.durationMs?"• "+fmtDur(f.meta.durationMs):""} ${f.meta?.height?"• "+fmtRes(f.meta.width,f.meta.height):""}${dtHtml}</div></div><button class="mini-btn" data-act="sel">${sel?"✓":"Sel"}</button>${f.mediaType==="video"?`<button class="mini-btn" data-act="trim">Edit</button>`:""}<button class="mini-btn" data-act="more">•••</button>`;
    }

    el.ondragstart=(ev)=>{
      const dragPaths = state.split.selected.has(f.path) ? Array.from(state.split.selected) : [f.path];
      if(ev.dataTransfer){
        ev.dataTransfer.effectAllowed="copyMove";
        ev.dataTransfer.setData("application/x-deckvault-items", JSON.stringify({hostId:state.split.hostId, paths:dragPaths}));
        const absUrl=new URL(hostMediaUrl(state.split.hostId,"/api/stream",{path:f.path}), window.location.origin).href;
        ev.dataTransfer.setData("DownloadURL", `application/octet-stream:${f.name}:${absUrl}`);
      }
    };
    el.onclick=(ev)=>{
      const act = ev.target?.dataset?.act;
      if(act==="sel"){ ev.stopPropagation(); handleSplitSelectClick(idx, f.path, ev.shiftKey); return; }
      if(act==="trim"){ ev.stopPropagation(); openFileViewer(f, true, state.split.hostId); return; }
      if(act==="move"){ ev.stopPropagation(); openTransferModal([f], true, state.split.hostId); return; }
      if(act==="more"){ ev.stopPropagation(); showCtxMenu(ev, f, state.split.hostId); return; }
      if(ev.shiftKey){ handleSplitSelectClick(idx, f.path, true); return; }
      if(state.split.selected.size>0 || ev.ctrlKey || ev.metaKey){
        handleSplitSelectClick(idx, f.path, false);
      }
    };
    el.ondblclick=(ev)=>{
      if(!ev.target?.dataset?.act){
        const tw = el.querySelector(".thumb-wrap");
        const jumpSec = (prefs.clickScrubJump !== false && tw?.dataset?.scrubSec) ? parseFloat(tw.dataset.scrubSec) || 0 : 0;
        openFileViewer(f, false, state.split.hostId, jumpSec);
      }
    };
    el.oncontextmenu=(ev)=>showCtxMenu(ev, f, state.split.hostId);
    wrap.appendChild(el);
  });
  area.appendChild(wrap);
}

/* Built-In Compressor & Upscaler Studio */
function openOptimizeSelected(tab="compress"){
  const files=getSelectedFiles().filter(f=>f.mediaType==="video"||f.mediaType==="image");
  if(!files.length){ showToast("Select video or image files to optimize"); return; }
  openOptimizeModal(files, tab, state.activeHostId);
}
async function openOptimizeModal(items, tab="compress", hostOverride=""){
  const valid=(items||[]).filter(Boolean);
  if(!valid.length) return;
  const v=document.getElementById("vidEl");
  if(v && !v.paused) v.pause();
  state.opt.items=valid;
  state.opt.hostId=hostOverride || state.activeHostId;
  state.opt.tab=tab;
  const first=valid[0];
  document.getElementById("optTitle").textContent = valid.length>1 ? `Optimize ${valid.length} Items` : `Optimize: ${first.name}`;
  const totalBytes=valid.reduce((a,x)=>a+(x.sizeBytes||0),0);
  const resTxt = first.meta?.width ? `${first.meta.width}×${first.meta.height}` : (first.mediaType||"media").toUpperCase();
  document.getElementById("optSub").textContent = `${fmt(totalBytes)} • ${resTxt}${valid.length>1?" (batch)":""}`;
  document.getElementById("optimizeModal").classList.add("open");
  switchOptTab(tab);
}
function switchOptTab(tab){
  state.opt.tab=tab;
  document.getElementById("optTabCmp").classList.toggle("active", tab==="compress");
  document.getElementById("optTabUp").classList.toggle("active", tab==="upscale");
  renderOptimizeBody();
}
function renderOptimizeBody(){
  const body=document.getElementById("optBody");
  const first=state.opt.items[0];
  if(!first) return;
  const totalBefore=state.opt.items.reduce((a,x)=>a+(x.sizeBytes||0),0);
  const ow=first.meta?.width || 1920, oh=first.meta?.height || 1080;

  const showExecRow = state.opt.hostId !== state.localHostId && !isMobileHostObj(state.hosts.find(x=>x.hostId===state.opt.hostId));
  const execRowHtml = showExecRow ? `
        <label style="font-size:12px">Process On (CPU/FFmpeg Engine)
          <select class="input" id="${state.opt.tab==="compress"?"cmpExecTarget":"upExecTarget"}" style="width:100%;margin-top:4px">${buildExecTargetOptions(state.opt.hostId)}</select>
        </label>` : "";

  if(state.opt.tab==="compress"){
    body.innerHTML=`
      <div class="est-box" id="cmpEstBox">
        <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:6px">
          <span>Before: <b>${fmt(totalBefore)}</b></span>
          <span>Estimated After: <b id="cmpEstAfter" style="color:var(--success);font-size:15px">Calculating...</b></span>
          <span id="cmpEstPct" style="font-size:12px;color:var(--primary);font-weight:700"></span>
        </div>
        <div class="est-bar"><div class="est-bar-fill" id="cmpEstBar" style="width:55%"></div></div>
        <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)" id="cmpEstNote">Drag sliders or click Sample Probe for 1.5s real FFmpeg prediction</div>
      </div>
      <div class="section-card">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <label style="font-size:12px">Resolution
            <select class="input" id="cmpHeight" onchange="refreshOptimizeEstimate(false)" style="width:100%;margin-top:4px">
              <option value="0">Keep Original</option>
              <option value="1080">1080p HD</option>
              <option value="720">720p Compact</option>
              <option value="480">480p Web/Mobile</option>
            </select>
          </label>
          <label style="font-size:12px">Codec
            <select class="input" id="cmpCodec" onchange="refreshOptimizeEstimate(false)" style="width:100%;margin-top:4px">
              <option value="h264">H.264 (Maximum Compatibility)</option>
              <option value="h265">H.265 / HEVC (~35% Smaller)</option>
            </select>
          </label>
        </div>
        <div>
          <div style="display:flex;justify-content:space-between;font-size:12px"><span>Compression CRF (higher = smaller file)</span><b id="cmpCrfVal">24</b></div>
          <input type="range" id="cmpCrf" min="18" max="34" value="24" oninput="document.getElementById('cmpCrfVal').textContent=this.value;refreshOptimizeEstimate(false)" style="width:100%"/>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <label style="font-size:12px">Audio Bitrate
            <select class="input" id="cmpAudio" onchange="refreshOptimizeEstimate(false)" style="width:100%;margin-top:4px">
              <option value="192">192 kbps High</option>
              <option value="128" selected>128 kbps Standard</option>
              <option value="64">64 kbps Voice/Compact</option>
              <option value="0">Mute (Remove Audio)</option>
            </select>
          </label>
          <label style="font-size:12px">Exact Target Size MB (0 = Use CRF)
            <input type="number" class="input" id="cmpTargetMb" min="0" step="1" value="0" oninput="refreshOptimizeEstimate(false)" style="width:100%;margin-top:4px"/>
          </label>
        </div>
        ${execRowHtml}
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <select class="input" id="cmpSaveMode" style="padding:5px 9px">
            <option value="copy">Save as Copy (_compressed)</option>
            <option value="overwrite">Save Over Original</option>
          </select>
          <label style="font-size:11px;color:var(--muted);display:inline-flex;align-items:center;gap:4px" title="When overwriting, move the replaced original to Recycle Bin (uncheck to replace directly without recycling)"><input type="checkbox" id="cmpRecycle" ${prefs.recycleDefault ? "checked" : ""}/> Recycle Old</label>
          <button class="pill-btn" onclick="refreshOptimizeEstimate(true)" title="Runs 1.5s test encode on PC to predict exact final MB">⚡ Sample Probe Exact Size</button>
          <span style="flex:1"></span>
          <button class="pill-btn" id="cmpQueueBtn" onclick="executeCompress(true)">+ Add to Queue</button>
          <button class="pill-btn primary" id="cmpRunBtn" onclick="executeCompress(false)">Run Now (${state.opt.items.length})</button>
        </div>
        <div id="optLiveProgress" class="est-box" style="display:none">
          <div style="display:flex;justify-content:space-between;font-size:12px"><b id="optProgLabel">Working...</b><b id="optProgPct" style="color:var(--primary)">0%</b></div>
          <div class="job-prog-track"><div class="job-prog-fill" id="optProgFill" style="width:0%"></div></div>
          <div id="optProgActions" style="display:flex;gap:6px;flex-wrap:wrap"></div>
        </div>
      </div>
    `;
    refreshOptimizeEstimate(false);
  }else{
    body.innerHTML=`
      <div class="est-box">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
          <span>Input: <b>${ow} × ${oh}</b> (${fmt(first.sizeBytes)})</span>
          <span>Output: <b id="upOutDims" style="color:var(--primary);font-size:14px">${ow*2} × ${oh*2}</b></span>
        </div>
        <div style="font-size:11px;color:var(--muted)" id="upNote">Hover any setting below or inspect the live guide box to see what each filter does and its CPU cost.</div>
      </div>
      <div class="section-card">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <label style="font-size:12px" title="Target output resolution. 2x doubles dimensions (capped at 4K); presets target standard widths.">Upscale Target
            <select class="input" id="upPreset" onchange="updateUpscalePreviewInfo()" style="width:100%;margin-top:4px" title="Choose target dimensions for the upscaled video or photo">
              <option value="2x">2x Resolution Boost</option>
              <option value="4k">4K UHD (3840 wide)</option>
              <option value="1440p">1440p QHD (2560 wide)</option>
              <option value="1080p">1080p FHD (1920 wide)</option>
            </select>
          </label>
          <label style="font-size:12px" title="CAS: crisp real-world detail • Anime: smooth cel lines + light denoise • Restore: deband + cleanup for compressed footage">Upscale Engine Mode
            <select class="input" id="upMode" onchange="updateUpscalePreviewInfo()" style="width:100%;margin-top:4px" title="Select enhancement profile matching your footage type">
              <option value="cas" selected>Crisp CAS (Lanczos + Contrast Adaptive Sharpen)</option>
              <option value="anime">Anime / Screen Capture Line-Art</option>
              <option value="restore">Restore & Clean Compressed Video</option>
            </select>
          </label>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <label style="font-size:12px" title="Contrast Adaptive Sharpening (CAS) restores crisp texture edges without creating white halos">CAS Detail Sharpening
            <select class="input" id="upSharpen" onchange="updateUpscalePreviewInfo()" style="width:100%;margin-top:4px" title="Higher values produce crisper edges after upscaling">
              <option value="0.4">Subtle (0.4)</option>
              <option value="0.9" selected>Crisp Enhancement (0.9)</option>
              <option value="1.35">Ultra Sharp (1.35)</option>
            </select>
          </label>
          <label style="font-size:12px" title="Off: fastest • Fast Temporal (hqdn3d): light cleanup • Studio HQ (nlmeans): deep grain removal (heaviest CPU, slowest)">Denoise Level
            <select class="input" id="upDenoiseMode" onchange="updateUpscalePreviewInfo()" style="width:100%;margin-top:4px" title="Grain & compression noise removal intensity">
              <option value="off">Off (Clean Source — Fastest)</option>
              <option value="fast">Fast Temporal (hqdn3d)</option>
              <option value="hq">Studio High Quality (nlmeans — Heavy CPU)</option>
            </select>
          </label>
        </div>
        <div class="est-box" id="upExplainBox" style="gap:5px;font-size:11px;line-height:1.45;padding:9px 11px"></div>
        <label style="display:flex;justify-content:space-between;align-items:center;font-size:12px;gap:10px" title="Removes stepped blocky bands in dark scenes, shadows, and clear skies">
          <div><div>De-band Dark Color Compression Blocks</div><div style="font-size:10px;color:var(--muted)">Smooths stepped color gradients in skies & shadows (low CPU cost)</div></div>
          <input type="checkbox" id="upDeband" onchange="updateUpscalePreviewInfo()"/>
        </label>
        <label style="display:flex;justify-content:space-between;align-items:center;font-size:12px;gap:10px" title="Reduces handheld camera jitter using FFmpeg deshake filter">
          <div><div>Stabilize Shaky Camera Motion (deshake)</div><div style="font-size:10px;color:var(--muted)">Dampens handheld shake before scaling (moderate CPU cost)</div></div>
          <input type="checkbox" id="upStabilize" onchange="updateUpscalePreviewInfo()"/>
        </label>
        <label style="display:flex;justify-content:space-between;align-items:center;font-size:12px;gap:10px" title="Generates intermediate frames via FFmpeg framerate interpolation for 60 FPS playback">
          <div><div>Smooth 60 FPS Motion Interpolation (Video Only)</div><div style="font-size:10px;color:var(--muted)">Blends intermediate frames to output 60fps — Heavy CPU & longer render</div></div>
          <input type="checkbox" id="upFps60" onchange="updateUpscalePreviewInfo()"/>
        </label>
        ${execRowHtml}
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <select class="input" id="upSaveMode" style="padding:5px 9px">
            <option value="copy">Save as Copy (_upscaled)</option>
            <option value="overwrite">Save Over Original</option>
          </select>
          <label style="font-size:11px;color:var(--muted);display:inline-flex;align-items:center;gap:4px" title="When overwriting, move the replaced original to Recycle Bin (uncheck to replace directly without recycling)"><input type="checkbox" id="upRecycle" ${prefs.recycleDefault ? "checked" : ""}/> Recycle Old</label>
          <span style="flex:1"></span>
          <button class="pill-btn" id="upQueueBtn" onclick="executeUpscale(true)">+ Add to Queue</button>
          <button class="pill-btn primary" id="upRunBtn" onclick="executeUpscale(false)">Upscale Now (${state.opt.items.length})</button>
        </div>
        <div id="optLiveProgress" class="est-box" style="display:none">
          <div style="display:flex;justify-content:space-between;font-size:12px"><b id="optProgLabel">Working...</b><b id="optProgPct" style="color:var(--primary)">0%</b></div>
          <div class="job-prog-track"><div class="job-prog-fill" id="optProgFill" style="width:0%"></div></div>
          <div id="optProgActions" style="display:flex;gap:6px;flex-wrap:wrap"></div>
        </div>
      </div>
    `;
    updateUpscalePreviewInfo();
  }
}
function updateUpscalePreviewInfo(){
  const first=state.opt.items[0]; if(!first) return;
  const ow=first.meta?.width||1280, oh=first.meta?.height||720;
  const p=document.getElementById("upPreset")?.value||"2x";
  let nw=ow*2, nh=oh*2;
  if(p==="4k"){ nw=3840; nh=Math.round(oh*(3840/Math.max(1,ow))); }
  else if(p==="1440p"){ nw=2560; nh=Math.round(oh*(2560/Math.max(1,ow))); }
  else if(p==="1080p"){ nw=1920; nh=Math.round(oh*(1920/Math.max(1,ow))); }
  const lbl=document.getElementById("upOutDims");
  if(lbl) lbl.textContent=`${nw} × ${nh} (${p.toUpperCase()})`;

  const box=document.getElementById("upExplainBox");
  if(!box) return;
  const mode=document.getElementById("upMode")?.value||"cas";
  const sharp=document.getElementById("upSharpen")?.value||"0.9";
  const dn=document.getElementById("upDenoiseMode")?.value||"off";
  const deband=!!document.getElementById("upDeband")?.checked;
  const stab=!!document.getElementById("upStabilize")?.checked;
  const fps60=!!document.getElementById("upFps60")?.checked;

  const modeDesc = {
    cas: "<b>Crisp CAS:</b> Lanczos high-precision scaling + Contrast Adaptive Sharpening. Best all-rounder for camera footage, vlogs & gameplay.",
    anime: "<b>Anime / Line-Art:</b> Applies light temporal cleanup + sharp edge preservation tuned for animation, cartoons & crisp UI captures.",
    restore: "<b>Restore & Clean:</b> Auto-enables color debanding + temporal denoising before scaling to rescue older or heavily compressed MP4s."
  }[mode] || "";
  const dnDesc = {
    off: "<b>Denoise Off:</b> Fastest render; leaves natural film texture untouched.",
    fast: "<b>Fast Temporal (hqdn3d):</b> Smooths light digital grain & macroblocks with minimal extra CPU time.",
    hq: "<b>Studio HQ (nlmeans):</b> Deep non-local means noise removal — very clean results, <b>heavy CPU load &amp; slow render</b>."
  }[dn] || "";
  const isHeavy = dn==="hq" || fps60;
  const isMod = !isHeavy && (dn==="fast" || stab || mode!=="cas");
  const speedBadge = isHeavy
    ? `<span style="color:var(--warn);font-weight:700">⚡ Render Load: Heavy CPU (Slow — best run on Main PC)</span>`
    : (isMod ? `<span style="color:var(--primary);font-weight:700">⚡ Render Load: Moderate</span>` : `<span style="color:var(--success);font-weight:700">⚡ Render Load: Fast</span>`);
  box.innerHTML = `<div>${modeDesc}</div><div>${dnDesc}</div><div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;padding-top:3px;border-top:1px solid rgba(255,255,255,.06)"><span>CAS Strength: <b>${sharp}</b>${deband?" • Deband ON":""}${stab?" • Deshake ON":""}${fps60?" • 60fps ON":""}</span>${speedBadge}</div>`;
}
async function refreshOptimizeEstimate(sampleProbe){
  const first=state.opt.items[0]; if(!first) return;
  const afterEl=document.getElementById("cmpEstAfter"), pctEl=document.getElementById("cmpEstPct"), barEl=document.getElementById("cmpEstBar"), noteEl=document.getElementById("cmpEstNote");
  if(!afterEl) return;
  if(sampleProbe) afterEl.textContent="Sampling 1.5s encode...";
  try{
    const est = await sysFetch("/api/media/compress-estimate", {
      method:"POST", headers:{"Content-Type":"application/json"},
      silent: !sampleProbe, busyLabel: "Sampling exact size...",
      body:JSON.stringify({
        hostId: state.opt.hostId,
        path: first.path,
        sizeBytes: first.sizeBytes||0,
        width: first.meta?.width||0,
        height: first.meta?.height||0,
        durationMs: first.meta?.durationMs||0,
        targetHeight: Number(document.getElementById("cmpHeight").value)||0,
        crf: Number(document.getElementById("cmpCrf").value)||24,
        codec: document.getElementById("cmpCodec").value,
        audioKbps: Number(document.getElementById("cmpAudio").value),
        targetMb: Number(document.getElementById("cmpTargetMb").value)||0,
        sampleProbe: !!sampleProbe,
      })
    });
    const ratio = est.estimatedBytes / Math.max(1, first.sizeBytes);
    const totalBefore = state.opt.items.reduce((a,x)=>a+(x.sizeBytes||0),0);
    const totalEst = state.opt.items.length>1 ? Math.round(totalBefore*ratio) : est.estimatedBytes;
    const savedPct = Math.round((1 - (totalEst / Math.max(1, totalBefore))) * 100);
    afterEl.textContent = "~" + fmt(totalEst);
    afterEl.style.color = savedPct >= 0 ? "var(--success)" : "var(--warn)";
    pctEl.textContent = savedPct >= 0 ? `Saves ~${savedPct}%` : `Larger (+${Math.abs(savedPct)}%)`;
    barEl.style.width = Math.max(4, Math.min(100, Math.round((totalEst / Math.max(1, totalBefore))*100))) + "%";
    noteEl.textContent = `Out: ${est.newWidth}×${est.newHeight} • ${est.encoderUsed} (${est.method==="sample_probe"?"1.5s Sample Probe Verified":est.method})`;
  }catch(e){ afterEl.textContent="Estimate unavailable"; }
}
async function executeCompress(queueOnly=false){
  if(state._submittingJob) return;
  const btn=document.getElementById("cmpRunBtn"), qBtn=document.getElementById("cmpQueueBtn");
  const saveMode=document.getElementById("cmpSaveMode").value;
  const execTarget=document.getElementById("cmpExecTarget")?.value || "local";
  if(!queueOnly && saveMode==="overwrite" && document.getElementById("videoOverlay").classList.contains("open")){
    closeVideoOverlay(); await new Promise(r=>setTimeout(r, 120));
  }
  const payloads = state.opt.items.map(item=>({
    hostId:state.opt.hostId,
    execTarget,
    path:item.path,
    targetHeight:Number(document.getElementById("cmpHeight").value)||0,
    crf:Number(document.getElementById("cmpCrf").value)||24,
    codec:document.getElementById("cmpCodec").value,
    audioKbps:Number(document.getElementById("cmpAudio").value),
    targetMb:Number(document.getElementById("cmpTargetMb").value)||0,
    saveMode,
    recycleOriginal: !!document.getElementById("cmpRecycle")?.checked,
  }));
  state._submittingJob = true;
  if(btn){ btn.disabled=true; if(!queueOnly) btn.textContent="Starting..."; }
  if(qBtn){ qBtn.disabled=true; }
  try{
    const res = await enqueueJobs("compress", payloads, true);
    if(queueOnly){
      showToast(`Added ${payloads.length} file(s) to Info Queue!`);
      closeDialog("optimizeModal");
      return;
    }
    if(qBtn){ qBtn.textContent="Queued ✓"; qBtn.disabled=true; }
    const jobs = res.jobs || (res.job ? [res.job] : []);
    state.activeOptJobIds = jobs.map(j=>j.id);
    const box=document.getElementById("optLiveProgress");
    if(box){
      box.style.display="flex";
      document.getElementById("optProgActions").innerHTML = state.activeOptJobIds.map(id=>`<button class="mini-btn" data-cancel-job="${id}" style="color:var(--danger)" onclick="cancelJob('${id}')">Cancel</button>`).slice(0,1).join("");
    }
  }catch(e){
    showToast("Compression failed: "+e.message);
    if(btn){ btn.disabled=false; btn.textContent=`Run Now (${state.opt.items.length})`; }
    if(qBtn){ qBtn.disabled=false; qBtn.textContent="+ Add to Queue"; }
  }finally{
    state._submittingJob = false;
  }
}
async function executeUpscale(queueOnly=false){
  if(state._submittingJob) return;
  const btn=document.getElementById("upRunBtn"), qBtn=document.getElementById("upQueueBtn");
  const saveMode=document.getElementById("upSaveMode").value;
  const execTarget=document.getElementById("upExecTarget")?.value || "local";
  if(!queueOnly && saveMode==="overwrite" && document.getElementById("videoOverlay").classList.contains("open")){
    closeVideoOverlay(); await new Promise(r=>setTimeout(r, 120));
  }
  const payloads = state.opt.items.map(item=>({
    hostId:state.opt.hostId,
    execTarget,
    path:item.path,
    preset:document.getElementById("upPreset").value,
    mode:document.getElementById("upMode").value,
    sharpen:Number(document.getElementById("upSharpen").value),
    denoiseMode:document.getElementById("upDenoiseMode").value,
    denoise:document.getElementById("upDenoiseMode").value!=="off",
    deband:document.getElementById("upDeband").checked,
    stabilize:document.getElementById("upStabilize").checked,
    fps60:document.getElementById("upFps60").checked,
    crf:19,
    saveMode,
    recycleOriginal: !!document.getElementById("upRecycle")?.checked,
  }));
  state._submittingJob = true;
  if(btn){ btn.disabled=true; if(!queueOnly) btn.textContent="Starting..."; }
  if(qBtn){ qBtn.disabled=true; }
  try{
    const res = await enqueueJobs("upscale", payloads, true);
    if(queueOnly){
      showToast(`Added ${payloads.length} upscale job(s) to Info Queue!`);
      closeDialog("optimizeModal");
      return;
    }
    if(qBtn){ qBtn.textContent="Queued ✓"; qBtn.disabled=true; }
    const jobs = res.jobs || (res.job ? [res.job] : []);
    state.activeOptJobIds = jobs.map(j=>j.id);
    const box=document.getElementById("optLiveProgress");
    if(box){
      box.style.display="flex";
      document.getElementById("optProgActions").innerHTML = state.activeOptJobIds.map(id=>`<button class="mini-btn" data-cancel-job="${id}" style="color:var(--danger)" onclick="cancelJob('${id}')">Cancel</button>`).slice(0,1).join("");
    }
  }catch(e){
    showToast("Upscale failed: "+e.message);
    if(btn){ btn.disabled=false; btn.textContent=`Upscale Now (${state.opt.items.length})`; }
    if(qBtn){ qBtn.disabled=false; qBtn.textContent="+ Add to Queue"; }
  }finally{
    state._submittingJob = false;
  }
}

/* Cross-Device Move & Copy */
async function openTransferModal(items, move, sourceHostOverride=""){
  state.transferItems=items; state.transferMove=move; state.transferSourceHostId=sourceHostOverride||state.activeHostId; state.transferHostId=state.transferSourceHostId;
  document.getElementById("transferTitle").textContent=`${move?"Move":"Copy"} ${items.length} item(s)`;
  document.getElementById("transferModal").classList.add("open");
  setTransferMove(move);
  await pickTransferHost(state.transferHostId);
}
function setTransferMove(m){state.transferMove=m;document.getElementById("modeMoveChip").classList.toggle("active",m);document.getElementById("modeCopyChip").classList.toggle("active",!m)}
async function pickTransferHost(hid){
  state.transferHostId=hid;
  const chips=document.getElementById("transferHostChips"); chips.innerHTML="";
  state.hosts.forEach(h=>{const c=document.createElement("button");c.className="chip"+(h.hostId===hid?" active":"");c.textContent=h.label||h.name;c.onclick=()=>pickTransferHost(h.hostId);chips.appendChild(c)});
  const r=await hostApi(hid,"/api/roots");
  const first=(r.drives&&r.drives[0]?.path)||(r.quickFolders&&r.quickFolders[0]?.path)||"";
  if(first)await loadTransferDir(first);
}
async function loadTransferDir(path){
  state.transferPath=path; document.getElementById("transferPathLbl").textContent=path;
  const d=await hostApi(state.transferHostId,"/api/list?"+new URLSearchParams({path,sort:"name",order:"asc",filter:"all"}).toString());
  state.transferParent=d.parentPath||"";
  const box=document.getElementById("transferFoldersList"); box.innerHTML="";
  (d.folders||[]).forEach(f=>{const b=document.createElement("button");b.className="tree-row";b.innerHTML=`<div class="tree-row-top"><span>📁</span><span class="tree-row-name">${f.name}</span></div>`;b.onclick=()=>loadTransferDir(f.path);box.appendChild(b)});
}
function transferUp(){if(state.transferParent)loadTransferDir(state.transferParent)}
async function createTransferSubfolder(){const n=await dvPrompt("New Folder Name","","Create");if(!n)return;await hostApi(state.transferHostId,"/api/folder/create",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({parentDir:state.transferPath,name:n})});loadTransferDir(state.transferPath)}
async function executeTransfer(){
  const paths=state.transferItems.map(i=>i.path);
  const srcHid=state.transferSourceHostId||state.activeHostId;
  try{
    if(state.transferHostId===srcHid){
      await hostApi(srcHid,"/api/file/transfer",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({paths,destinationDir:state.transferPath,move:state.transferMove,conflict:"rename"})});
    }else{
      await sysFetch("/api/fleet/relay",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sourceHostId:srcHid,targetHostId:state.transferHostId,paths,destinationDir:state.transferPath,move:state.transferMove})});
    }
    showToast((state.transferMove?"Moved ":"Copied ")+paths.length+" item(s)");
    closeDialog("transferModal"); clearSelection();
    if(state.currentPath)await loadFolder(state.currentPath);
    if(state.split.open && state.split.currentPath)await loadSplitFolder(state.split.currentPath);
  }catch(e){showToast("Transfer failed: "+e.message)}
}

/* Upload + Drag & Drop (With Real Byte-Level Progress Bar) */
async function uploadLocalFiles(files){
  if(!files||!files.length||!state.currentPath)return;
  const bid = beginBusy("Uploading...", 0);
  try{
    for(let i=0;i<files.length;i++){
      const f = files[i];
      await new Promise((resolve, reject)=>{
        const xhr = new XMLHttpRequest();
        const url = hostUrl(state.activeHostId,"/api/file/upload?"+new URLSearchParams({dir:state.currentPath,name:f.name,conflict:"rename"}).toString());
        xhr.open("POST", url);
        if(state.token) xhr.setRequestHeader("X-DeckVault-Token", state.token);
        xhr.upload.onprogress = (ev)=>{
          if(ev.lengthComputable && ev.total>0){
            const pct = ((i + (ev.loaded / ev.total)) / files.length) * 100;
            setBusyProgress(bid, pct, `Uploading ${f.name}`);
          }
        };
        xhr.onload = ()=> (xhr.status>=200 && xhr.status<300) ? resolve() : reject(new Error(xhr.responseText || `HTTP ${xhr.status}`));
        xhr.onerror = ()=> reject(new Error("Upload network error"));
        xhr.send(f);
      });
    }
    showToast("Uploaded "+files.length+" file(s)");
    await loadFolder(state.currentPath);
  }catch(e){showToast("Upload failed: "+e.message)}
  finally{ endBusy(bid); }
}
window.addEventListener("dragover",e=>{if(e.dataTransfer?.types?.includes("Files")){e.preventDefault();document.getElementById("dropMask").classList.add("open")}});
window.addEventListener("dragleave",e=>{if(!e.relatedTarget)document.getElementById("dropMask").classList.remove("open")});
window.addEventListener("drop",e=>{if(e.dataTransfer?.files?.length){e.preventDefault();document.getElementById("dropMask").classList.remove("open");uploadLocalFiles(e.dataTransfer.files)}});

function liveThemePref(key, val, lblId, suffix=""){
  prefs[key] = val;
  if(lblId){ const el = document.getElementById(lblId); if(el) el.textContent = String(val) + suffix; }
  applyVisualPrefs();
}
function randomizeThemeColors(){
  const rh = () => Math.floor(Math.random() * 360);
  const h1 = rh(), h2 = (h1 + 35 + Math.floor(Math.random() * 110)) % 360;
  const toHex = (h, s, l) => { const [r, g, b] = hslToRgb(h, s, l); return rgbToHex(r, g, b); };
  prefs.useCustomColors = true;
  prefs.customAccent = toHex(h1, 78 + Math.random() * 18, 62 + Math.random() * 10);
  prefs.customSecondary = toHex(h2, 75 + Math.random() * 20, 62 + Math.random() * 10);
  prefs.customBg = toHex(h1, 35, 6);
  prefs.hueShift = 0; prefs.satBoost = 100; prefs.shadeShift = 0;
  savePrefs(); applyVisualPrefs(); openSettingsModal();
}
function resetColorTweaks(){
  prefs.hueShift = 0; prefs.satBoost = 100; prefs.shadeShift = 0;
  prefs.glowIntensity = prefs.surfaceStyle === "neon" ? 80 : 25;
  prefs.uiRadius = 15;
  savePrefs(); applyVisualPrefs(); openSettingsModal();
}
function copyThemePreset(){
  const keys = ["palette","surfaceStyle","useCustomColors","customAccent","customSecondary","customBg","hueShift","satBoost","shadeShift","uiRadius","glowIntensity","uiFont","ambientMesh","ambientEffect","ambientDensity","ambientSpeed","ambientOpacity","ambientTint","ambientPauseOnVideo"];
  const obj = {};
  keys.forEach(k => obj[k] = prefs[k]);
  const code = JSON.stringify(obj);
  if(navigator.clipboard?.writeText) navigator.clipboard.writeText(code).then(()=>showToast("Theme preset copied to clipboard")).catch(()=>showThemedPrompt("Copy Theme Preset Code", code, code, ()=>{}));
  else showThemedPrompt("Copy Theme Preset Code", code, code, ()=>{});
}
function pasteThemePreset(){
  showThemedPrompt("Paste Theme Preset Code", "Paste a DeckVault theme JSON code below:", "", (raw)=>{
    if(!raw) return;
    try{
      const obj = JSON.parse(raw);
      Object.assign(prefs, obj);
      prefs.pureBlack = (prefs.surfaceStyle !== "tonal" && prefs.surfaceStyle !== "light");
      savePrefs(); applyVisualPrefs(); openSettingsModal(); showToast("Theme preset applied!");
    }catch{ showToast("Invalid theme code"); }
  });
}

/* Comprehensive Settings Modal (Full Color Studio, Surface Styles, Ambient Weather & Controls) */
function openSettingsModal(){
  const ip=state.localIps[0]||"127.0.0.1";
  const body=document.getElementById("settingsBody");
  const curPal = normalizePaletteKey(prefs.palette);
  const curSurf = SURFACE_STYLES[prefs.surfaceStyle] ? prefs.surfaceStyle : "lumen_studio";
  const isLumenCur = isLumenStyle(curSurf);
  const swatchesHtml = Object.entries(PALETTE_SPECS).map(([key, sp])=>{
    const active = !prefs.useCustomColors && curPal === key;
    return `<button class="swatch-card ${active?"active":""}" onclick="prefs.useCustomColors=false;setPref('palette','${key}');openSettingsModal()">
      <div class="swatch-dots">
        <span class="swatch-dot" style="background:${sp.primary}"></span>
        <span class="swatch-dot" style="background:${sp.secondary}"></span>
        <span class="swatch-dot" style="background:${sp.tonalCard}"></span>
      </div>
      <span class="swatch-name">${sp.label}</span>
    </button>`;
  }).join("");
  const surfChipsHtml = Object.entries(SURFACE_STYLES).map(([key, st])=>{
    const active = curSurf === key;
    return `<button class="chip ${active?"active":""}" onclick="prefs.surfaceStyle='${key}';prefs.pureBlack=( '${key}' !== 'tonal' && '${key}' !== 'light' );savePrefs();applyVisualPrefs();openSettingsModal()">${st.label}</button>`;
  }).join("");
  const effChipsHtml = [
    ["none","Off"],["snow","Snow"],["rain","Rain"],["sakura","Sakura"],
    ["embers","Embers"],["fireflies","Fireflies"],["stars","Stars"],["matrix","Matrix"]
  ].map(([k,lbl])=>`<button class="chip ${(prefs.ambientEffect||"none")===k?"active":""}" onclick="prefs.ambientEffect='${k}';savePrefs();applyVisualPrefs();openSettingsModal()">${lbl}</button>`).join("");
  const fontChipsHtml = [
    ["geist","Geist (Lumen)"],["system","System"],["sans","Clean Sans"],["rounded","Rounded"],["mono","Mono"]
  ].map(([k,lbl])=>`<button class="chip ${(prefs.uiFont||"geist")===k?"active":""}" onclick="prefs.uiFont='${k}';savePrefs();applyVisualPrefs();openSettingsModal()">${lbl}</button>`).join("");
  const lumenNoteHtml = isLumenCur
    ? `<div style="padding:8px 10px;border-radius:10px;border:1px solid var(--border);background:var(--elev);font-size:11px;color:var(--muted)"><b style="color:var(--text)">${SURFACE_STYLES[curSurf].label}</b> layout active — pick <b style="color:var(--text)">Plain Black</b> / <b style="color:var(--text)">Silver Ice</b> for pure monochrome OLED, or any color palette, custom picker, glow, and animated effect below.</div>`
    : "";
  body.innerHTML=`
    <div class="section-card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
        <strong style="font-size:13px">Appearance &amp; Color Studio</strong>
        <div style="display:flex;gap:6px">
          <button class="mini-btn" onclick="copyThemePreset()">Copy Theme</button>
          <button class="mini-btn" onclick="pasteThemePreset()">Paste Theme</button>
        </div>
      </div>
      <div style="font-size:11px;color:var(--muted)">Color Palette (${Object.keys(PALETTE_SPECS).length} Curated Themes)</div>
      <div class="theme-grid">${swatchesHtml}</div>

      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:6px;flex-wrap:wrap">
        <label style="display:flex;align-items:center;gap:7px;font-size:12px;cursor:pointer"><input type="checkbox" ${prefs.useCustomColors?"checked":""} onchange="prefs.useCustomColors=this.checked;savePrefs();applyVisualPrefs();openSettingsModal()"/><span><b>Custom Any-Color Picker</b></span></label>
        <div style="display:flex;gap:6px">
          <button class="mini-btn" onclick="randomizeThemeColors()">Randomize</button>
          <button class="mini-btn" onclick="resetColorTweaks()">Reset Tweaks</button>
        </div>
      </div>
      <div class="color-pick-row">
        <label class="color-pill"><input class="color-well" type="color" value="${prefs.customAccent||"#60a5fa"}" oninput="prefs.useCustomColors=true;liveThemePref('customAccent',this.value,'lblAcc')" onchange="savePrefs()"/><div><div style="font-weight:700">Accent</div><div id="lblAcc" style="font-size:10px;color:var(--muted)">${prefs.customAccent||"#60a5fa"}</div></div></label>
        <label class="color-pill"><input class="color-well" type="color" value="${prefs.customSecondary||"#c084fc"}" oninput="prefs.useCustomColors=true;liveThemePref('customSecondary',this.value,'lblSec')" onchange="savePrefs()"/><div><div style="font-weight:700">Secondary</div><div id="lblSec" style="font-size:10px;color:var(--muted)">${prefs.customSecondary||"#c084fc"}</div></div></label>
        <label class="color-pill"><input class="color-well" type="color" value="${prefs.customBg||"#091324"}" oninput="prefs.useCustomColors=true;liveThemePref('customBg',this.value,'lblBg')" onchange="savePrefs()"/><div><div style="font-weight:700">Base Tint</div><div id="lblBg" style="font-size:10px;color:var(--muted)">${prefs.customBg||"#091324"}</div></div></label>
      </div>

      <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Hue Shift (All Shades)</span><b id="lblHue">${prefs.hueShift||0}&deg;</b></div><input type="range" min="-180" max="180" step="2" value="${prefs.hueShift||0}" oninput="liveThemePref('hueShift',Number(this.value),'lblHue','°')" onchange="savePrefs()" style="width:100%"/></div>
      <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Color Vibrancy / Saturation</span><b id="lblSat">${prefs.satBoost??100}%</b></div><input type="range" min="50" max="150" step="2" value="${prefs.satBoost??100}" oninput="liveThemePref('satBoost',Number(this.value),'lblSat','%')" onchange="savePrefs()" style="width:100%"/></div>
      <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Surface Shade / Depth</span><b id="lblShade">${prefs.shadeShift||0}</b></div><input type="range" min="-20" max="25" step="1" value="${prefs.shadeShift||0}" oninput="liveThemePref('shadeShift',Number(this.value),'lblShade','')" onchange="savePrefs()" style="width:100%"/></div>

      <div style="font-size:11px;color:var(--muted);margin-top:4px">Surface Style (Lumen Studio default · Classic styles kept below)</div>
      <div class="chip-row">${surfChipsHtml}</div>
      <div style="font-size:11px;color:var(--muted)">${SURFACE_STYLES[curSurf].subtitle}</div>
      ${lumenNoteHtml}

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:4px">
        <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Corner Roundness</span><b id="lblRad">${prefs.uiRadius??15}px</b></div><input type="range" min="4" max="22" step="1" value="${prefs.uiRadius??15}" oninput="liveThemePref('uiRadius',Number(this.value),'lblRad','px')" onchange="savePrefs()" style="width:100%"/></div>
        <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Accent Glow</span><b id="lblGlow">${prefs.glowIntensity??25}%</b></div><input type="range" min="0" max="100" step="5" value="${prefs.glowIntensity??25}" oninput="liveThemePref('glowIntensity',Number(this.value),'lblGlow','%')" onchange="savePrefs()" style="width:100%"/></div>
      </div>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px;flex-wrap:wrap">
        <span>Font Style</span>
        <div class="chip-row">${fontChipsHtml}</div>
      </div>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Ambient Aurora Backdrop Mesh</span><input type="checkbox" ${prefs.ambientMesh?"checked":""} onchange="setPref('ambientMesh',this.checked)"/></label>
    </div>

    <div class="section-card">
      <strong style="font-size:13px">Ambient Weather &amp; Particles (AyuGram-Style)</strong>
      <div class="chip-row">${effChipsHtml}</div>
      <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px">
        <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Density</span><b id="lblAmbD">${prefs.ambientDensity??70}%</b></div><input type="range" min="20" max="160" step="5" value="${prefs.ambientDensity??70}" oninput="liveThemePref('ambientDensity',Number(this.value),'lblAmbD','%')" onchange="savePrefs()" style="width:100%"/></div>
        <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Speed</span><b id="lblAmbS">${prefs.ambientSpeed??100}%</b></div><input type="range" min="30" max="220" step="5" value="${prefs.ambientSpeed??100}" oninput="liveThemePref('ambientSpeed',Number(this.value),'lblAmbS','%')" onchange="savePrefs()" style="width:100%"/></div>
        <div><div style="display:flex;justify-content:space-between;font-size:11px"><span>Opacity</span><b id="lblAmbO">${prefs.ambientOpacity??65}%</b></div><input type="range" min="15" max="100" step="5" value="${prefs.ambientOpacity??65}" oninput="liveThemePref('ambientOpacity',Number(this.value),'lblAmbO','%')" onchange="savePrefs()" style="width:100%"/></div>
      </div>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Tint Particles with Theme Accent</span><input type="checkbox" ${prefs.ambientTint?"checked":""} onchange="setPref('ambientTint',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Hide Particles Completely During Video (Off = Player Bars Only)</span><input type="checkbox" ${prefs.ambientPauseOnVideo?"checked":""} onchange="setPref('ambientPauseOnVideo',this.checked)"/></label>
    </div>
    <div class="section-card">
      <strong style="font-size:13px">Panels &amp; Folder Tree</strong>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Left Navigation Rail</span><input type="checkbox" ${prefs.showRail?"checked":""} onchange="setPref('showRail',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Right Details Inspector</span><input type="checkbox" ${prefs.showInspector?"checked":""} onchange="setPref('showInspector',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Drive Gauges in Left Panel</span><input type="checkbox" ${prefs.showDriveStrips?"checked":""} onchange="setPref('showDriveStrips',this.checked);renderDriveAndQuickStrips()"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Quick Folders Strip</span><input type="checkbox" ${prefs.showQuickFolders?"checked":""} onchange="setPref('showQuickFolders',this.checked);renderDriveAndQuickStrips()"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Subfolder Sizes &amp; Usage Bars</span><input type="checkbox" ${prefs.showTreeCounts?"checked":""} onchange="setPref('showTreeCounts',this.checked);if(state.currentPath)loadTree(state.currentPath)"/></label>
    </div>
    <div class="section-card">
      <strong style="font-size:13px">Gallery, Cards &amp; Sorting</strong>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px">
        <span>Default View</span>
        <div class="chip-row">
          <button class="chip ${prefs.viewMode==="gallery"?"active":""}" onclick="setPref('viewMode','gallery');openSettingsModal()">Gallery</button>
          <button class="chip ${prefs.viewMode==="list"?"active":""}" onclick="setPref('viewMode','list');openSettingsModal()">List</button>
        </div>
      </div>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px">
        <span>Default Sort Order</span>
        <div class="chip-row">
          ${[["size:desc","Size ↓"],["name:asc","Name A–Z"],["date:desc","Newest"],["duration:desc","Longest"],["type:asc","Type"]].map(([v,lbl])=>`<button class="chip ${prefs.sort===v?"active":""}" onclick="prefs.sort='${v}';savePrefs();applyVisualPrefs();if(state.currentPath)loadFolder(state.currentPath);openSettingsModal()">${lbl}</button>`).join("")}
        </div>
      </div>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px">
        <span>Thumbnail Aspect Ratio</span>
        <div class="chip-row">
          ${[["16/10","16:10"],["16/9","16:9"],["4/3","4:3"],["1/1","1:1"],["3/4","3:4"]].map(([v,lbl])=>`<button class="chip ${prefs.cardAspect===v?"active":""}" onclick="setPref('cardAspect','${v}');openSettingsModal()">${lbl}</button>`).join("")}
        </div>
      </div>
      <div><div style="display:flex;justify-content:space-between;font-size:12px"><span>Grid Columns (0 = Auto)</span><b>${prefs.gridCols===0?"Auto":prefs.gridCols}</b></div><input type="range" min="0" max="8" value="${prefs.gridCols}" oninput="setPref('gridCols',Number(this.value));openSettingsModal()" style="width:100%"/></div>
      <div><div style="display:flex;justify-content:space-between;font-size:12px"><span>Auto Card Width</span><b>${prefs.cardMinPx} px</b></div><input type="range" min="130" max="340" step="10" value="${prefs.cardMinPx}" oninput="setPref('cardMinPx',Number(this.value))" style="width:100%"/></div>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Compact List Rows</span><input type="checkbox" ${prefs.compactList?"checked":""} onchange="setPref('compactList',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Hover Storyboard Scrubbing on Video Cards</span><input type="checkbox" ${prefs.hoverStoryboard?"checked":""} onchange="setPref('hoverStoryboard',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Start Video at Scrubbed Timestamp When Clicking Card</span><input type="checkbox" ${prefs.clickScrubJump!==false?"checked":""} onchange="setPref('clickScrubJump',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show File Sizes</span><input type="checkbox" ${prefs.showSizes?"checked":""} onchange="setPref('showSizes',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Duration Badges</span><input type="checkbox" ${prefs.showDuration?"checked":""} onchange="setPref('showDuration',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Resolution Badges (4K/1080p)</span><input type="checkbox" ${prefs.showResolution?"checked":""} onchange="setPref('showResolution',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Filenames on Grid Cards</span><input type="checkbox" ${prefs.showFilenames?"checked":""} onchange="setPref('showFilenames',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Show Modified Dates on Cards</span><input type="checkbox" ${prefs.showDates?"checked":""} onchange="setPref('showDates',this.checked)"/></label>
    </div>
    <div class="section-card">
      <strong style="font-size:13px">Video Player &amp; Space-Saver Studio Defaults</strong>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Auto-Play Videos on Open</span><input type="checkbox" ${prefs.autoPlayVideos!==false?"checked":""} onchange="setPref('autoPlayVideos',this.checked)"/></label>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Play From Hover-Scrubbed Position When Opening Video</span><input type="checkbox" ${prefs.clickScrubJump!==false?"checked":""} onchange="setPref('clickScrubJump',this.checked)"/></label>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px"><span>Default Playback Speed</span><div class="chip-row">${[0.5,1.0,1.25,1.5,2.0].map(sp=>`<button class="chip ${Math.abs((prefs.defaultSpeed||1)-sp)<0.05?"active":""}" onclick="setPref('defaultSpeed',${sp});openSettingsModal()">${sp}x</button>`).join("")}</div></div>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px"><span>Skip / Seek Step</span><div class="chip-row">${[5,10,15,30].map(s=>`<button class="chip ${prefs.seekStep===s?"active":""}" onclick="setPref('seekStep',${s});openSettingsModal()">${s}s</button>`).join("")}</div></div>
      <div style="display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:12px"><span>Default Cut Mode</span><div class="chip-row">${[["lossless","Lossless Copy"],["compress","Cut + Compress"]].map(([k,lbl])=>`<button class="chip ${(prefs.defaultTrimMode||"lossless")===k?"active":""}" onclick="setPref('defaultTrimMode','${k}');openSettingsModal()">${lbl}</button>`).join("")}</div></div>
      <div><div style="display:flex;justify-content:space-between;font-size:12px"><span>Default Compression Quality (CRF)</span><b>${prefs.defaultCrf}</b></div><input type="range" min="16" max="32" value="${prefs.defaultCrf}" oninput="setPref('defaultCrf',Number(this.value))" style="width:100%"/></div>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Send Replaced / Deleted Originals to Recycle Bin</span><input type="checkbox" ${prefs.recycleDefault?"checked":""} onchange="setPref('recycleDefault',this.checked)"/></label>
    </div>
    <div class="section-card">
      <strong style="font-size:13px">Pop-Out Video Player &amp; Windows Default Apps (MPC-HC Replacement)</strong>
      <div style="font-size:12px;color:var(--muted);line-height:1.45">
        Register <b>DeckVault Player</b> for MP4, MKV, MOV, AVI, WEBM &amp; more so double-clicking any video opens our minimalist, auto-hiding floating player (<code>Ctrl+T</code> Always on Top, <code>PgUp/PgDn</code> folder playlist, hover storyboard, 200% volume boost).
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="pill-btn primary" onclick="registerWindowsVideoPlayer(true)">⭐ Set as Windows Video Player</button>
        <button class="pill-btn" onclick="openInPopoutPlayer('', state.localHostId)">⤢ Launch Pop-Out Player</button>
      </div>
    </div>
    <div class="section-card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
        <strong style="font-size:13px">Google Drive Backup Destination (Local or Unlinked rclone)</strong>
        <span class="job-badge" style="${state.gdrive?.rcloneAvailable ? ((state.gdrive?.rcloneRemotes||[]).length ? "background:#183424;color:var(--success)" : "background:var(--primary-container);color:var(--primary)") : "background:#3a191d;color:var(--danger)"}">
          ${state.gdrive?.rcloneAvailable ? ((state.gdrive?.rcloneRemotes||[]).length ? "rclone: " + escHtml((state.gdrive.rcloneRemotes||[]).join(", ")) : "rclone Installed • Not Signed In") : "rclone Missing"}
        </span>
      </div>
      <div style="font-size:12px;color:var(--muted)">
        ${state.gdrive?.driveAppInstalled ? "Google Drive for Desktop detected. " : ""}Use an <b>rclone remote</b> (e.g. <code>gdrive:MyFolder</code>) to create folders &amp; upload to Google Drive without linking any local folder.
      </div>
      <input class="input" id="gdRemoteInput" placeholder="rclone remote / folder (e.g. gdrive:Uploads)" value="${escHtml(state.gdrive?.savedRemote||"")}" style="width:100%"/>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
        <input class="input" id="gdNewFolderInput" placeholder="New Drive folder name (creates via rclone)" style="flex:1;min-width:180px"/>
        <button class="pill-btn" onclick="createRcloneFolder('gdNewFolderInput','gdRemoteInput')">+ Create Drive Folder</button>
        <button class="pill-btn" onclick="startRcloneSetup()">${(state.gdrive?.rcloneRemotes||[]).length ? "Reconnect rclone" : "Sign In (rclone)"}</button>
      </div>
      <input class="input" id="gdDirInput" placeholder="Optional local folder (e.g. G:\\My Drive\\DeckVault Backup)" value="${(state.gdrive?.savedDir||"").replace(/"/g,'&quot;')}" style="width:100%"/>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Prefer rclone (unlinked upload) over local folder</span><input type="checkbox" id="gdPreferRcloneChk" ${state.gdrive?.preferRclone?"checked":""}/></label>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="pill-btn primary" onclick="saveGDriveConfig()">Save Google Drive Settings</button>
        <a href="https://drive.google.com/drive/my-drive" target="_blank"><button class="pill-btn" type="button">Open Google Drive Web</button></a>
      </div>
    </div>
    <div class="section-card">
      <strong style="font-size:13px">This PC Companion Server &amp; 1-Click Auto-Update</strong>
      <div id="pcUpdateBox" style="font-size:12px;color:var(--muted);line-height:1.5">
        Running Companion <b>v${escHtml(state.updateInfo?.currentVersion || state.serverVersion || "1.4.9")}</b>
        ${state.updateInfo ? (state.updateInfo.updateAvailable
          ? ` &bull; <b style="color:var(--success)">v${escHtml(state.updateInfo.latestVersion)} available (${fmt(state.updateInfo.assetSize)})</b>`
          : ` &bull; <span style="color:var(--success)">Up to date (latest: v${escHtml(state.updateInfo.latestVersion)})</span>`) : ""}
        <br/>Wi-Fi IPs: <b>${state.localIps.join(", ")||ip}</b> : 48720
        <br/>Pairing PIN: <b style="color:var(--primary)">${state.localPin}</b>
        <br/>Browser / iPhone URL: <b>http://${ip}:48720/</b> &bull; APK URL: <b>http://${ip}:48720/DeckVault.apk</b>
      </div>
      <label style="display:flex;justify-content:space-between;font-size:12px"><span>Auto-check GitHub for updates on startup</span><input type="checkbox" ${prefs.autoCheckUpdates!==false?"checked":""} onchange="setPref('autoCheckUpdates',this.checked)"/></label>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="pill-btn primary" onclick="closeDialog('settingsModal');openUpdatesModal()">Updates &amp; Changelog</button>
        <button class="pill-btn" onclick="rotatePcPin()">Generate New PIN</button>
        <button class="pill-btn" onclick="rescanActive()">Rescan Disks</button>
        <button class="pill-btn" onclick="ensureFirewall()">Allow Firewall Port</button>
        <button class="pill-btn danger" onclick="prefs=Object.assign({},DEFAULT_PREFS);savePrefs();applyVisualPrefs();renderBrowser();openSettingsModal();showToast('Reset UI preferences to defaults')">Reset UI Defaults</button>
      </div>
    </div>
  `;
  document.getElementById("settingsModal").classList.add("open");
}

function renderChangelogMarkdown(md){
  const lines = String(md || "").split(/\r?\n/);
  const out = [];
  const fmtInline = (s) => escHtml(s)
    .replace(/`([^`]+)`/g, '<code style="background:var(--elev);border:1px solid var(--border);border-radius:5px;padding:1px 5px;font-size:11px">$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong style="color:var(--text)">$1</strong>');
  for(const raw of lines){
    const line = raw.trimEnd();
    const tr = line.trim();
    if(!tr) continue;
    if(tr.startsWith("# ")) continue;
    if(tr.startsWith("## ")){
      out.push(`<div style="margin-top:12px;padding:6px 10px;border-radius:9px;background:var(--primary-container);color:var(--on-primary-container,var(--primary));font-weight:800;font-size:12px">${fmtInline(tr.slice(3))}</div>`);
    }else if(tr.startsWith("### ")){
      out.push(`<div style="margin-top:8px;font-weight:700;font-size:12px;color:var(--primary)">${fmtInline(tr.slice(4))}</div>`);
    }else if(tr.startsWith("- ") || tr.startsWith("* ")){
      const indent = line.length - line.trimStart().length;
      const ml = indent >= 2 ? 20 : 8;
      out.push(`<div style="margin-left:${ml}px;margin-top:3px;font-size:12px;color:var(--muted);line-height:1.45">&bull; ${fmtInline(tr.slice(2))}</div>`);
    }else{
      out.push(`<div style="margin-top:4px;font-size:12px;color:var(--muted);line-height:1.45">${fmtInline(tr)}</div>`);
    }
  }
  return out.join("") || '<div style="font-size:12px;color:var(--muted)">No changelog entries available yet.</div>';
}

function setUpdatesTab(tab){
  state.updatesTab = tab;
  renderUpdatesModal();
}

async function openUpdatesModal(){
  document.getElementById("updatesModal").classList.add("open");
  if(!state.updateInfo){
    document.getElementById("updatesBody").innerHTML = '<div style="font-size:12px;color:var(--muted);padding:16px">Checking GitHub releases &amp; changelog...</div>';
    await checkPcUpdate(true, true);
  }
  renderUpdatesModal();
}

function renderUpdatesModal(){
  const body = document.getElementById("updatesBody");
  if(!body) return;
  const info = state.updateInfo;
  if(!info){
    body.innerHTML = `<div class="section-card"><div style="font-size:12px;color:var(--muted)">Could not load GitHub release info yet. Click <b>Check GitHub</b> above to retry.</div></div>`;
    return;
  }
  const tab = state.updatesTab || (info.updateAvailable ? "new" : "changelog");
  const releases = info.releases || [];
  const newerReleases = releases.filter(r => r.isNewer);
  const relCardsHtml = (list) => list.length ? list.map(r => `
    <div class="section-card" style="padding:11px;gap:6px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
        <div style="display:flex;align-items:center;gap:6px">
          <strong style="font-size:12px;color:${r.isNewer?"var(--primary)":"var(--text)"}">${escHtml(r.name || r.tag)}</strong>
          ${r.isNewer ? `<span class="badge" style="position:static;background:var(--primary-container);color:var(--on-primary-container,var(--primary));border-color:var(--primary)">NEW</span>` : ""}
          ${r.hasPcZip ? `<span class="badge" style="position:static">Windows</span>` : ""}
          ${r.hasApk ? `<span class="badge" style="position:static">Android APK</span>` : ""}
        </div>
        <span style="font-size:11px;color:var(--muted)">${r.publishedAt ? new Date(r.publishedAt).toLocaleDateString() : ""}</span>
      </div>
      <div>${renderChangelogMarkdown(r.notes)}</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:4px">
        ${r.hasPcZip ? `<button class="mini-btn" type="button" style="${r.isNewer?"border-color:var(--primary);color:var(--primary)":""}" onclick="applyPcUpdate('${escHtml(r.tag)}')">${r.version === info.currentVersion ? `Reinstall v${escHtml(r.version)}` : (r.isNewer ? `Install v${escHtml(r.version)}` : `Revert to v${escHtml(r.version)}`)}</button>` : ""}
        ${r.hasApk ? `<a href="${escHtml(r.apkUrl)}" target="_blank"><button class="mini-btn" type="button">Download APK</button></a>` : ""}
        ${r.htmlUrl ? `<a href="${escHtml(r.htmlUrl)}" target="_blank"><button class="mini-btn" type="button">View on GitHub</button></a>` : ""}
      </div>
    </div>
  `).join("") : `<div class="section-card"><div style="font-size:12px;color:var(--muted)">No newer releases found — you're running the latest build (<b>v${escHtml(info.currentVersion)}</b>).</div></div>`;

  let tabContent = "";
  if(tab === "new"){
    tabContent = newerReleases.length
      ? relCardsHtml(newerReleases)
      : relCardsHtml(releases.filter(r => r.version === info.latestVersion).slice(0, 1));
  }else if(tab === "releases"){
    tabContent = relCardsHtml(releases);
  }else{
    tabContent = `<div class="section-card">${renderChangelogMarkdown(info.changelogMarkdown)}</div>`;
  }

  body.innerHTML = `
    <div class="section-card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
        <div>
          <div style="font-size:13px;font-weight:700">
            Installed: <span style="color:var(--primary)">v${escHtml(info.currentVersion)}</span>
            &bull;
            ${info.updateAvailable
              ? `<span style="color:var(--success)">v${escHtml(info.latestVersion)} Available (${fmt(info.assetSize)})</span>`
              : `<span style="color:var(--success)">Up to date (Latest Windows: v${escHtml(info.latestVersion)})</span>`}
          </div>
          <div style="font-size:11px;color:var(--muted);margin-top:3px">
            Latest Android APK: <b>v${escHtml(info.latestApkVersion || "1.4.6")}</b>
            ${info.latestApkUrl ? ` &bull; <a href="${escHtml(info.latestApkUrl)}" target="_blank" style="color:var(--primary)">Download APK</a>` : ""}
            &bull; Install Dir: <code style="font-size:10px">${escHtml(info.installDir || "")}</code>
          </div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${info.downloadUrl ? `<button class="pill-btn ${info.updateAvailable?"primary":""}" id="pcUpdateApplyBtn" onclick="applyPcUpdate()">${info.updateAvailable ? `1-Click Update to v${escHtml(info.latestVersion)} &amp; Restart` : "Reinstall Latest v" + escHtml(info.latestVersion)}</button>` : ""}
        </div>
      </div>
      <label style="display:flex;justify-content:space-between;font-size:12px;margin-top:4px"><span>Auto-check GitHub for updates when opening DeckVault</span><input type="checkbox" ${prefs.autoCheckUpdates!==false?"checked":""} onchange="setPref('autoCheckUpdates',this.checked)"/></label>
      <div id="pcUpdateProgressWrap" style="display:none;flex-direction:column;gap:4px">
        <div style="display:flex;justify-content:space-between;font-size:11px"><span id="pcUpdateProgMsg" style="color:var(--primary)">Updating...</span><b id="pcUpdateProgPct">0%</b></div>
        <div class="bar"><div id="pcUpdateProgBar" style="width:0%"></div></div>
      </div>
    </div>
    <div class="chip-row">
      <button class="chip ${tab==="new"?"active":""}" onclick="setUpdatesTab('new')">${newerReleases.length ? `What's New (${newerReleases.length})` : "Latest Release Notes"}</button>
      <button class="chip ${tab==="changelog"?"active":""}" onclick="setUpdatesTab('changelog')">Full Changelog</button>
      <button class="chip ${tab==="releases"?"active":""}" onclick="setUpdatesTab('releases')">All GitHub Releases (${releases.length})</button>
    </div>
    <div style="display:flex;flex-direction:column;gap:8px">${tabContent}</div>
  `;
}

let _pcUpdatePoll = null;
async function checkPcUpdate(force=false, silent=false){
  try{
    const info = await sysFetch("/api/desktop/update/check" + (force ? "?force=1" : ""), { silent });
    state.updateInfo = info;
    state.serverVersion = info.currentVersion || state.serverVersion;
    const badge = document.getElementById("titleUpdateBtn");
    if(badge){
      if(info.updateAvailable){
        badge.style.display = "inline-flex";
        badge.style.borderColor = "var(--primary)";
        badge.style.color = "var(--primary)";
        badge.textContent = "Update v" + info.latestVersion;
      }else{
        badge.style.display = "inline-flex";
        badge.style.borderColor = "";
        badge.style.color = "";
        badge.textContent = "Updates";
      }
    }
    if(document.getElementById("updatesModal")?.classList.contains("open")) renderUpdatesModal();
    if(document.getElementById("settingsModal")?.classList.contains("open")) openSettingsModal();
    if(!silent){
      showToast(info.updateAvailable ? `Update v${info.latestVersion} available!` : `You're on the latest version (v${info.currentVersion})`);
    }else if(info.updateAvailable){
      showToast(`DeckVault v${info.latestVersion} is ready — click Updates to see What's New & update`);
    }
  }catch(e){
    if(!silent) showToast("Update check failed: " + e.message);
  }
}

async function applyPcUpdate(targetTag=""){
  const btn = document.getElementById("pcUpdateApplyBtn");
  if(btn){ btn.disabled = true; btn.textContent = targetTag ? `Installing ${targetTag}...` : "Starting Update..."; }
  const wrap = document.getElementById("pcUpdateProgressWrap");
  if(wrap) wrap.style.display = "flex";
  try{
    await sysFetch("/api/desktop/update/apply", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(targetTag ? {tag: targetTag} : {}), silent:true
    });
    if(_pcUpdatePoll) clearInterval(_pcUpdatePoll);
    _pcUpdatePoll = setInterval(async ()=>{
      try{
        const st = await sysFetch("/api/desktop/update/status", { silent:true });
        const msgEl = document.getElementById("pcUpdateProgMsg");
        const pctEl = document.getElementById("pcUpdateProgPct");
        const barEl = document.getElementById("pcUpdateProgBar");
        const pct = Math.max(0, Math.min(100, Number(st.progressPct || 0)));
        if(msgEl) msgEl.textContent = st.message || "Updating...";
        if(pctEl) pctEl.textContent = Math.round(pct) + "%";
        if(barEl) barEl.style.width = pct.toFixed(1) + "%";
        if(st.state === "error"){
          clearInterval(_pcUpdatePoll); _pcUpdatePoll = null;
          showToast(st.message || "Update failed");
          if(btn){ btn.disabled = false; btn.textContent = "Retry Update"; }
        }else if(st.state === "restarting"){
          clearInterval(_pcUpdatePoll); _pcUpdatePoll = null;
          showToast("Restarting DeckVault Companion...");
          waitForReconnectAndReload();
        }
      }catch{
        clearInterval(_pcUpdatePoll); _pcUpdatePoll = null;
        waitForReconnectAndReload();
      }
    }, 350);
  }catch(e){
    showToast("Could not start update: " + e.message);
    if(btn){ btn.disabled = false; btn.textContent = "Retry Update"; }
  }
}

function waitForReconnectAndReload(){
  let tries = 0;
  const t = setInterval(async ()=>{
    tries++;
    try{
      const r = await fetch("/api/ping", { cache:"no-store" });
      if(r.ok && tries >= 3){
        clearInterval(t);
        location.reload();
      }
    }catch{}
    if(tries > 45) clearInterval(t);
  }, 600);
}

async function rotatePcPin(){ const r=await sysFetch("/api/desktop/pin/new",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"}); state.localPin=r.pin; showToast("New PC PIN: "+r.pin); openSettingsModal(); updateFooter(document.getElementById("footerLeft").textContent); }
async function ensureFirewall(){ const r=await sysFetch("/api/desktop/firewall",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"}); showToast(r.message||"Firewall checked"); }

async function saveGDriveConfig(){
  const savedDir=document.getElementById("gdDirInput").value.trim();
  const savedRemote=document.getElementById("gdRemoteInput").value.trim();
  const preferRclone=!!document.getElementById("gdPreferRcloneChk")?.checked || (!!savedRemote && !savedDir);
  state.gdrive=await sysFetch("/api/gdrive/configure",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({savedDir,savedRemote,preferRclone})});
  showToast(preferRclone ? "Google Drive rclone destination saved" : "Google Drive backup destination saved");
}

function backupSelectionToGDrive(){
  const paths=Array.from(state.selected);
  if(paths.length) backupPathsToGDrive(paths);
}

async function backupPathsToGDrive(paths, hostOverride=""){
  if(!paths || !paths.length) return;
  try{
    state.gdrive = await sysFetch("/api/gdrive/status");
    const hasTarget = (state.gdrive.savedDir || state.gdrive.savedRemote);
    if(!hasTarget){
      showToast("Set an rclone remote/folder (e.g. gdrive:Uploads) or Google Drive folder first");
      openCloudModal();
      return;
    }
    const viaRclone = !!(state.gdrive.savedRemote && (state.gdrive.preferRclone || !state.gdrive.savedDir));
    showToast(`Uploading ${paths.length} item(s) to Google Drive${viaRclone ? " via rclone" : ""}...`);
    const res = await sysFetch("/api/gdrive/backup", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({sourceHostId:hostOverride||state.activeHostId, paths, preferRclone: viaRclone})
    });
    showToast(`Uploaded ${res.backedUpCount} item(s) -> ${res.destination}`);
    clearSelection();
  }catch(e){showToast("Google Drive upload: "+e.message)}
}

/* Adjustable Left, Split & Right Panel Resizers */
(()=>{
  const lr=document.getElementById("leftResizer"), tp=document.getElementById("treePane");
  const sr=document.getElementById("splitResizer"), sp=document.getElementById("splitPane");
  const rr=document.getElementById("rightResizer"), ip=document.getElementById("inspPane");
  let mode=null;
  lr.onmousedown=(ev)=>{ ev.preventDefault(); mode="left"; lr.classList.add("dragging"); document.body.style.cursor="col-resize"; };
  if(sr) sr.onmousedown=(ev)=>{ ev.preventDefault(); mode="split"; sr.classList.add("dragging"); document.body.style.cursor="col-resize"; };
  rr.onmousedown=(ev)=>{ ev.preventDefault(); mode="right"; rr.classList.add("dragging"); document.body.style.cursor="col-resize"; };
  window.addEventListener("mouseup",()=>{
    if(mode){
      lr.classList.remove("dragging");
      if(sr) sr.classList.remove("dragging");
      rr.classList.remove("dragging");
      document.body.style.cursor="";
      savePrefs();
      mode=null;
    }
  });
  window.addEventListener("mousemove",(e)=>{
    if(mode==="left"){
      const railEl=document.getElementById("sideRail");
      const railW=(railEl && !railEl.classList.contains("hidden")) ? railEl.getBoundingClientRect().width : 0;
      const maxW=Math.min(640, Math.round(window.innerWidth * 0.48));
      prefs.folderWidthPx=Math.max(180,Math.min(maxW,Math.round(e.clientX-railW)));
      tp.style.width=prefs.folderWidthPx+"px";
    }else if(mode==="split" && state.split.open){
      const rEdge=sp.getBoundingClientRect().right;
      state.split.widthPx=Math.max(290,Math.min(window.innerWidth*0.62, rEdge-e.clientX));
      sp.style.flex=`0 0 ${state.split.widthPx}px`;
    }else if(mode==="right"){
      prefs.inspectorWidthPx=Math.max(210,Math.min(440,window.innerWidth-e.clientX));
      ip.style.width=prefs.inspectorWidthPx+"px";
    }
  });
})();

/* Marquee / Rubber-band Drag-to-Select in #browserArea */
(function initMarqueeSelect(){
  const box = document.createElement("div");
  box.id = "marqueeBox";
  box.style.cssText = "position:fixed;display:none;pointer-events:none;z-index:60;border:1.5px solid var(--primary);background:color-mix(in srgb,var(--primary) 16%,transparent);border-radius:6px;";
  document.body.appendChild(box);
  let active = false, started = false, sx = 0, sy = 0, baseSel = new Set();
  const area = document.getElementById("browserArea");
  if(!area) return;
  area.addEventListener("mousedown", (e)=>{
    if(e.button !== 0) return;
    if(e.target.closest(".media-card, .list-row, .folder-chip, .chip, .lumen-hero, .lumen-hero-resizer, .lumen-stats-grid, .lumen-stat-card, .lumen-filter-bar, button, input, a, select")) return;
    active = true; started = false;
    sx = e.clientX; sy = e.clientY;
    const additive = e.ctrlKey || e.metaKey || e.shiftKey;
    baseSel = additive ? new Set(state.selected) : new Set();
  });
  window.addEventListener("mousemove", (e)=>{
    if(!active) return;
    const dx = e.clientX - sx, dy = e.clientY - sy;
    if(!started && Math.hypot(dx, dy) < 6) return;
    started = true;
    const l = Math.min(sx, e.clientX), t = Math.min(sy, e.clientY);
    const r = Math.max(sx, e.clientX), b = Math.max(sy, e.clientY);
    box.style.left = l + "px"; box.style.top = t + "px";
    box.style.width = (r - l) + "px"; box.style.height = (b - t) + "px";
    box.style.display = "block";
    const nextSel = new Set(baseSel);
    area.querySelectorAll(".media-card[data-path], .list-row[data-path]").forEach(el=>{
      const cr = el.getBoundingClientRect();
      const hit = !(cr.right < l || cr.left > r || cr.bottom < t || cr.top > b);
      const p = el.dataset.path;
      if(hit) nextSel.add(p);
      el.classList.toggle("selected", nextSel.has(p));
      const chk = el.querySelector(".sel-check");
      if(chk) chk.textContent = nextSel.has(p) ? "✓" : "";
    });
    state.selected = nextSel;
    updateSelBar();
  });
  window.addEventListener("mouseup", ()=>{
    if(!active) return;
    active = false;
    box.style.display = "none";
    if(started){ started = false; renderBrowser(); }
  });
})();

/* VLC & File Browser Keyboard Shortcuts */
window.addEventListener("keydown",(e)=>{
  const tag=(e.target?.tagName||"").toUpperCase();
  const typing = tag==="INPUT"||tag==="TEXTAREA"||tag==="SELECT";
  const vidOpen = document.getElementById("videoOverlay").classList.contains("open");
  if(vidOpen && !typing){
    if(e.code==="Space"){e.preventDefault();togglePlay();}
    else if(e.key==="ArrowLeft"){e.preventDefault();seekVideoRel(-prefs.seekStep);}
    else if(e.key==="ArrowRight"){e.preventDefault();seekVideoRel(prefs.seekStep);}
    else if(e.key===","){e.preventDefault();nudgeFrame(-1);}
    else if(e.key==="."){e.preventDefault();nudgeFrame(1);}
    else if(e.key==="["){e.preventDefault();setTrimFromPlayhead(true);}
    else if(e.key==="]"){e.preventDefault();setTrimFromPlayhead(false);}
    else if(e.key==="c"||e.key==="C"){e.preventDefault();toggleCropOverlay();}
    else if(e.key==="p"||e.key==="P"){e.preventDefault();toggleCropPreview();}
    else if(e.key==="m"||e.key==="M"){e.preventDefault();toggleMute();}
    else if(e.key==="f"||e.key==="F"){e.preventDefault();toggleCinemaFullscreen();}
    else if(e.key==="Escape"){
      e.preventDefault();
      if(document.getElementById("videoOverlay").classList.contains("fullscreen-all")) toggleCinemaFullscreen(false);
      else closeVideoOverlay();
    }
    else { wakeCinemaHud(); }
    return;
  }
  if(!typing){
    if(e.ctrlKey && e.key.toLowerCase()==="a"){e.preventDefault();selectAllFiles();}
    else if(e.ctrlKey && e.key.toLowerCase()==="c" && (state.selected.size>0 || state.focusedFile)){
      e.preventDefault();
      const paths=state.selected.size>0 ? Array.from(state.selected) : [state.focusedFile.path];
      copyFilesToWindowsClipboard(state.activeHostId, paths);
    }
    else if(e.ctrlKey && e.key.toLowerCase()==="f"){e.preventDefault();document.getElementById("searchBox").focus();}
    else if(e.key==="Backspace"){e.preventDefault();goUp();}
    else if(e.key==="F2" && state.focusedFile){e.preventDefault();renamePrompt(state.focusedFile);}
    else if(e.key==="Delete" && (state.selected.size>0 || state.focusedFile)){
      e.preventDefault();
      deletePaths(state.selected.size>0 ? Array.from(state.selected) : [state.focusedFile.path], !!e.shiftKey);
    }
    else if(e.key==="Escape"){
      clearSelection();
      ["allDrivesOverlay","imageOverlay","docOverlay"].forEach(closeOverlay);
      ["devicesModal","transferModal","settingsModal","updatesModal","cloudModal","optimizeModal"].forEach(closeDialog);
    }
  }
});

initApp();
</script>
</body>
</html>"""
