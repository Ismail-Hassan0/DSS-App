"""
ui_kit.py - small visual kit for the DSS interface (no business logic).

* ICONS   : hand-drawn style line icons (slightly wobbly strokes + a offset colour blob,
            like a marker-pen sketch) instead of emoji.
* ic()    : inline <svg> for any icon      ic_uri() : same icon as a CSS data-URI
* medal() : rank badge 1/2/3/...
* HERO_SVG: the illustration used on the login page and the top banner.
"""
from urllib.parse import quote

INK = "#2B2A33"

# wobbly "marker blobs" that sit slightly off-register behind the line work
_BLOBS = [
    "M6.5 10.2C8.6 5.6 16.8 4.4 22.4 7.4c5.2 2.8 6.6 9.6 3.6 14.6-3 5-10.4 7-15.6 4.4C5.6 23.8 4.4 14 6.5 10.2Z",
    "M5 13c.8-5.6 8-9 14-7.4 6.2 1.6 9.2 8 7 13.6-2.2 5.4-9.6 8.4-15 6.2C5.6 23.6 4.4 17.2 5 13Z",
    "M7 8.4c4-3.6 12-3.2 16.4.4 4.2 3.6 4.6 10.8.6 15.4-4 4.6-12.2 5-16.6.8C3 20.6 3 12 7 8.4Z",
]
PEACH, SAND, SAGE, ROSE, SKY = "#FFC7A3", "#F8DDB2", "#CDE3CC", "#F6C4BC", "#CFE0EC"

# name -> (blob index, blob colour, strokes svg)
_ICONS = {
    "logo": (0, PEACH,
             '<path d="M9 24.5V17.2M15.4 24.6V12.4M21.8 24.3V15.4"/><path d="M6 25.8c6-.5 13.6-.6 20.4.1"/>'
             '<path d="M7.4 14c3.4-1.4 6.4-4 9-7.2M12.6 6.6l4.2-.4.5 4.2"/>'),
    "problem": (1, SAND,
                '<path d="M21.8 6.4l3.8 3.8-11.2 11.4-5 1.2 1.2-5Z"/><path d="M19.2 9l3.8 3.8"/>'
                '<path d="M7 26c2-1.4 3.6 1.2 5.6-.2s3.4-1 5.2-.4"/>'),
    "data": (2, SAGE,
             '<path d="M6.4 8.4c5.8-.8 13.2-.6 19.4.2.6 5.4.4 10.6-.2 15.8-6 .6-13 .6-19.2-.1-.6-5.4-.6-10.4 0-15.9Z"/>'
             '<path d="M6.2 14c6.4-.4 13-.4 19.4.1M6.3 19.2c6.2-.3 12.8-.2 19.2.1M13 8.6c-.3 5.2-.2 10.4.1 15.2"/>'),
    "tech": (0, SKY,
             '<path d="M6.5 10.4c6-.5 13-.5 19 0M6.5 16.2c6-.4 13-.4 19 .1M6.5 22c6-.5 13-.5 19 0"/>'
             '<ellipse cx="12" cy="10.4" rx="2.3" ry="2.1" fill="#fff"/><ellipse cx="20.4" cy="16.2" rx="2.2" ry="2.3" fill="#fff"/>'
             '<ellipse cx="10" cy="22" rx="2.3" ry="2.1" fill="#fff"/>'),
    "result": (1, PEACH,
               '<path d="M10.4 7.6c3.6-.4 7.4-.4 11.2 0-.2 5-.4 8.6-3 10.4-1.4.9-3.4.9-4.8 0-2.6-1.8-3.2-5.4-3.4-10.4Z"/>'
               '<path d="M10.4 9.4c-2.4-.4-3.8.8-3.4 2.8.4 1.8 2 2.8 3.8 3M21.6 9.4c2.4-.4 3.8.8 3.4 2.8-.4 1.8-2 2.8-3.8 3"/>'
               '<path d="M16 19.2v3.4M11.6 25.6c3-.6 6.6-.6 9.2 0"/>'),
    "tree": (2, SAGE,
             '<path d="M9.6 16.2c3.4 0 5 0 7.2-.2M16.8 16c2.6-.2 3.4-4.4 6.4-5.6M16.8 16.2c2.8 0 3.6 4.8 6.4 5.8"/>'
             '<rect x="5.2" y="13.4" width="5" height="5.2" rx="1.2" fill="#fff"/><circle cx="16.6" cy="16.1" r="2" fill="#fff"/>'
             '<circle cx="24.4" cy="9.8" r="2.1" fill="#fff"/><circle cx="24.4" cy="22.6" r="2.1" fill="#fff"/>'),
    "scale": (0, SAND,
              '<path d="M16 7.4v17.6M11 25.6c3.2-.5 6.6-.5 10 0"/><path d="M7 11.6c3-.8 6.6-1.8 9-1.6 2.4.2 5.6 1 9 1.6"/>'
              '<path d="M7.2 12.2c-.6 2.4-1.6 4.4-2.8 6.4 1.8 1.6 4.4 1.6 5.8.1-1-2-2.2-4-3-6.5Z"/>'
              '<path d="M24.8 12.2c.6 2.4 1.6 4.4 2.8 6.4-1.8 1.6-4.4 1.6-5.8.1 1-2 2.2-4 3-6.5Z"/>'),
    "download": (1, SKY,
                 '<path d="M16 7v12.4M10.8 14.6l5.2 5.2 5.4-5.4"/><path d="M7.4 21.4c-.2 2.2.2 3.4.6 4 5.4.6 11 .6 16.2 0 .5-.8.8-2 .6-4"/>'),
    "check": (2, SAGE, '<path d="M8 17.2c2.2 1.4 4 3.6 5.4 6C16.6 16.6 20.6 11.4 25.4 7.8"/>'),
    "warn": (1, SAND,
             '<path d="M16.2 6.4c-.8.2-1.4 1.2-2 2.4L7 22.4c-.8 1.6.2 3.2 2 3.2 4.6.4 9.4.4 14 0 1.8 0 2.8-1.6 2-3.2L17.8 8.8c-.6-1.2-1-2.2-1.6-2.4Z"/>'
             '<path d="M16 13.4c-.1 2.4 0 4.2.2 5.6"/><circle cx="16.2" cy="22.3" r=".7" fill="#2B2A33"/>'),
    "target": (0, ROSE,
               '<ellipse cx="16" cy="16" rx="10" ry="9.6"/><ellipse cx="16" cy="16.2" rx="5.6" ry="5.4"/>'
               '<circle cx="16" cy="16" r="1" fill="#2B2A33"/><path d="M16.4 15.6l7.6-7.6M21.4 7.6l2.8-.4-.4 3"/>'),
    "mail": (1, PEACH,
             '<path d="M5.8 9.6c6.6-.6 14-.6 20.4 0 .6 4.4.6 8.8 0 13.2-6.6.6-14 .6-20.4 0-.4-4.4-.4-8.8 0-13.2Z"/>'
             '<path d="M6.4 10.6c3.4 3 6.4 5.4 9.6 5.8 3.4-.6 6.4-2.8 9.8-5.8"/>'),
    "lock": (2, SKY,
             '<path d="M8.6 14.6c4.6-.6 10.2-.6 14.8 0 .4 3.2.4 6.4 0 9.6-4.6.6-10.2.6-14.8 0-.4-3.2-.4-6.4 0-9.6Z"/>'
             '<path d="M11.4 14.4c-.4-3.4.4-7 4.6-7 4.2 0 5 3.6 4.6 7"/><circle cx="16" cy="19" r="1.3" fill="#2B2A33"/><path d="M16 20.2v2"/>'),
    "user": (0, SAND,
             '<ellipse cx="16" cy="12" rx="4.2" ry="4.4"/><path d="M7.6 25.6c.4-4.6 3.8-7 8.4-7s8 2.4 8.4 7"/>'),
    "building": (1, SAGE,
                 '<path d="M8 25.8c-.2-5.4-.2-11 0-16.6 4-.8 8-.8 11.8-.2.3 5.6.3 11.2 0 16.8"/>'
                 '<path d="M19.8 14.6c1.8-.2 3.2-.2 4.4 0 .2 3.6.2 7.4 0 11.2"/>'
                 '<path d="M12 13.4h.3M15.6 13.4h.3M12 18h.3M15.6 18h.3M5.6 26c7-.6 14-.6 20.8 0"/>'),
    "bulb": (2, SAND,
             '<path d="M16 6.4c-4.4 0-7.2 3.2-6.8 7 .3 2.4 1.8 3.6 2.8 5.2.6 1 .6 1.8.6 2.6h6.8c0-.8 0-1.6.6-2.6 1-1.6 2.5-2.8 2.8-5.2.4-3.8-2.4-7-6.8-7Z"/>'
             '<path d="M13 24.6c2 .4 4 .4 6 0M14 27.4h4"/>'),
    "cross": (1, ROSE, '<path d="M9 9c4.6 4.4 9.6 9.4 14 14M23 9.4c-4.6 4.2-9.4 9.4-14 13.8"/>'),
    "logout": (0, ROSE,
               '<path d="M13 8.4c-3.2-.2-5.6-.2-6.4.4-.4 5-.4 10.4 0 15.4 1 .6 3.4.6 6.4.4"/>'
               '<path d="M12.6 16.4h12.4M20.6 11.6c1.8 1.4 3.2 2.8 4.8 4.8-1.6 2-3 3.4-4.8 4.8"/>'),
    "eraser": (2, ROSE,
               '<path d="M12.6 8.6l9.6 7.4-7 8.4-9.6-7.2Z"/><path d="M9.6 12.4l9.4 7.2M14 26c3.6-.4 7.4-.4 11 0"/>'),
    "book": (0, SKY,
             '<path d="M6.4 8.6c3.4-.8 6.8-.4 9.6 1.6 2.8-2 6.2-2.4 9.6-1.6.4 5.4.4 10.6 0 15.6-3.4-.6-6.8-.4-9.6 1.4-2.8-1.8-6.2-2-9.6-1.4-.4-5-.4-10.2 0-15.6Z"/>'
             '<path d="M16 10.4v15.2"/>'),
}


def _svg(name, size, color=INK, sw=1.8):
    b, blob_col, strokes = _ICONS[name]
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
            f'<path d="{_BLOBS[b]}" fill="{blob_col}" transform="translate(1.4 1.2)"/>'
            f'<g stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{strokes}</g></svg>')


def ic(name, size=22, color=INK):
    """Inline icon (use inside st.markdown(..., unsafe_allow_html=True))."""
    return f'<span class="ic">{_svg(name, size, color)}</span>'


def ic_uri(name, color=INK):
    """CSS-ready data URI of an icon, e.g. background:url(<this>)."""
    return 'url("data:image/svg+xml;utf8,' + quote(_svg(name, 32, color), safe="") + '")'


def medal(i):
    """Rank badge for position i (0-based): gold / silver / bronze / plain."""
    fills = ["#F7C65C", "#D9D9E0", "#E0A06E"]
    fill = fills[i] if i < 3 else "#F1E6DC"
    return (f'<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true">'
            f'<path d="M17 3.2c7.6-.2 13.8 5.4 13.6 13.4-.2 7.8-6 14.2-13.8 14.2C9.2 30.8 3.4 24.6 3.4 17 3.4 9.4 9.6 3.4 17 3.2Z" '
            f'fill="{fill}" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M8.4 9.6c2.2-2.2 5-3.2 7.6-3.2" stroke="#fff" stroke-width="1.8" stroke-linecap="round" opacity=".8" fill="none"/>'
            f'<text x="17" y="22" text-anchor="middle" font-family="Poppins,Inter,sans-serif" font-weight="800" font-size="14" fill="{INK}">{i + 1}</text></svg>')


# ----------------------------------------------------------------------------
# Illustration (login page + top banner): a phone showing a decision dashboard
# ----------------------------------------------------------------------------
HERO_SVG = """
<svg viewBox="0 0 470 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Decision dashboard illustration" class="hero-art">
<defs>
  <linearGradient id="gOrb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFCDA9"/><stop offset="1" stop-color="#F5895A"/></linearGradient>
  <linearGradient id="gPhone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFBE94"/><stop offset="1" stop-color="#F58F5B"/></linearGradient>
  <radialGradient id="gSph" cx=".35" cy=".3" r=".85"><stop offset="0" stop-color="#FFF6EE"/><stop offset="1" stop-color="#FFD7BC"/></radialGradient>
  <filter id="sh" x="-25%" y="-20%" width="150%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#B8531F" flood-opacity=".26"/></filter>
  <filter id="shS" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#B8531F" flood-opacity=".22"/></filter>
</defs>
<circle cx="46" cy="262" r="30" fill="url(#gSph)" opacity=".95"/>
<circle cx="440" cy="64" r="17" fill="url(#gSph)"/>
<circle cx="292" cy="206" r="142" fill="url(#gOrb)"/>
<g stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".95">
  <path d="M342 196H412V318"/><path d="M412 252H446"/>
</g>
<rect x="404" y="310" width="16" height="16" rx="3.5" fill="#fff"/>
<rect x="440" y="244" width="14" height="14" rx="3" fill="#fff"/>
<g filter="url(#sh)"><rect x="176" y="14" width="168" height="318" rx="32" fill="url(#gPhone)" stroke="#fff" stroke-width="7"/></g>
<rect x="238" y="24" width="44" height="7" rx="3.5" fill="#fff" opacity=".8"/>
<g filter="url(#sh)"><rect x="132" y="74" width="178" height="132" rx="15" fill="#fff"/></g>
<circle cx="276" cy="98" r="11" fill="#F9B88F"/>
<rect x="152" y="152" width="24" height="38" rx="5" fill="#F6CDB4"/>
<rect x="186" y="116" width="24" height="74" rx="5" fill="#F07F4B"/>
<rect x="220" y="136" width="24" height="54" rx="5" fill="#F6CDB4"/>
<rect x="254" y="160" width="24" height="30" rx="5" fill="#F6CDB4"/>
<path d="M146 194c40-1.4 100-1.4 150 0" stroke="#E4D3C6" stroke-width="2.4" stroke-linecap="round" fill="none"/>
<circle cx="198" cy="102" r="10" fill="#F07F4B"/><path d="M193 102.4l3.4 3.4 6-6.6" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="204" y="232" width="112" height="9" rx="4.5" fill="#fff" opacity=".9"/><rect x="204" y="232" width="72" height="9" rx="4.5" fill="#FFE3D0"/>
<rect x="214" y="254" width="74" height="24" rx="7" fill="#fff"/><rect x="230" y="264" width="42" height="5" rx="2.5" fill="#F5A27A"/>
<g filter="url(#shS)"><rect x="112" y="26" width="56" height="56" rx="16" fill="url(#gPhone)" stroke="#fff" stroke-width="3.5"/></g>
<g stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round"><circle cx="140" cy="46" r="7"/><path d="M127 69c1.4-8 6.4-11 13-11s11.6 3 13 11"/></g>
<g filter="url(#shS)"><rect x="40" y="132" width="88" height="62" rx="14" fill="#fff"/></g>
<path d="M50 180c8-14 14-4 22-12s14 8 22-8 14 2 26-10v30H50Z" fill="#FBD6BF"/>
<path d="M50 180c8-14 14-4 22-12s14 8 22-8 14 2 26-10" stroke="#F07F4B" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<g filter="url(#shS)"><rect x="62" y="214" width="56" height="56" rx="16" fill="#FFF1E6" stroke="#fff" stroke-width="3.5"/></g>
<path d="M78 243c4 3 7 7 9 11 5-11 11-19 19-25" stroke="#F07F4B" stroke-width="4.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<g filter="url(#shS)"><rect x="352" y="140" width="62" height="62" rx="18" fill="#fff"/></g>
<g stroke="#F07F4B" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="M368 171h12M380 171c6 0 6-12 14-12M380 171c6 0 6 12 14 12"/></g>
<rect x="362" y="165" width="9" height="11" rx="2.5" fill="#F07F4B"/><circle cx="395" cy="159" r="4.4" fill="#F07F4B"/><circle cx="395" cy="183" r="4.4" fill="#F07F4B"/>
<g filter="url(#shS)"><rect x="318" y="262" width="108" height="30" rx="15" fill="#FFD2B3" stroke="#fff" stroke-width="3"/></g>
<rect x="334" y="275" width="50" height="5" rx="2.5" fill="#fff"/>
<circle cx="406" cy="277" r="8.4" fill="#fff"/><circle cx="406" cy="277" r="3.2" fill="#F07F4B"/>
</svg>
"""
