/* Inline SVG symbols for the preview. No external assets or fonts are used.
   Each symbol is drawn in a 24x24 box. "kind" says how the symbol relates to the tradition:
   - "historical": used by the tradition itself in antiquity or as its own emblem
   - "conventional": a widely recognised modern or conventional emblem, not necessarily ancient
   - "neutral": a neutral pictorial marker chosen for this preview, not an emblem of the tradition
*/
(function () {
  "use strict";

  function star(points, outer, inner, cx, cy, rot) {
    var pts = [];
    var start = (rot === undefined ? -90 : rot) * Math.PI / 180;
    for (var i = 0; i < points * 2; i++) {
      var r = i % 2 === 0 ? outer : inner;
      var a = start + i * Math.PI / points;
      pts.push((cx + r * Math.cos(a)).toFixed(2) + "," + (cy + r * Math.sin(a)).toFixed(2));
    }
    return pts.join(" ");
  }

  var S = 'stroke="#1d1b16" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"';
  var F = 'fill="#1d1b16" stroke="none"';

  function cross(extra) {
    return '<path d="M12 3 V21 M6.5 9 H17.5" ' + S + '/>' + (extra || "");
  }

  function menorah() {
    var out = '<path d="M12 4.5 V18.5 M8.5 20 H15.5 M12 18.5 V20" ' + S + '/>';
    [3.5, 6.3, 9.2].forEach(function (dx) {
      out += '<path d="M' + (12 - dx) + ' 5 V10.5 C' + (12 - dx) + ' 15.5 12 16 12 16" ' + S + '/>';
      out += '<path d="M' + (12 + dx) + ' 5 V10.5 C' + (12 + dx) + ' 15.5 12 16 12 16" ' + S + '/>';
    });
    return out;
  }

  function starOfDavid() {
    return '<polygon points="12,3.5 19.4,16.3 4.6,16.3" ' + S + '/><polygon points="12,20.5 4.6,7.7 19.4,7.7" ' + S + '/>';
  }

  function crescentStar(extra) {
    return '<path d="M14.5 4.2 A8 8 0 1 0 14.5 19.8 A6.3 6.3 0 1 1 14.5 4.2 Z" ' + F + '/>' + (extra || "");
  }

  var symbols = {
    "animism": {
      name: "Spiral",
      kind: "neutral",
      note: "A neutral marker for the simplified starting point. Animism is a modern scholarly category and has no historical emblem.",
      svg: '<path d="M12 12.5 C12 10.8 14.2 10.6 14.6 12.4 C15.1 14.8 12.2 16.2 10.2 14.8 C7.6 12.9 8.6 8.6 11.8 7.8 C15.8 6.8 19 10.2 18.2 14.2 C17.3 18.6 12 20.4 8.2 18.2 C3.8 15.6 4.2 8.6 8.4 5.8" ' + S + '/>'
    },
    "prehistoric-near-east": {
      name: "Standing stones",
      kind: "neutral",
      note: "A neutral marker recalling Neolithic megaliths such as Gobekli Tepe. These traditions left no known emblem.",
      svg: '<path d="M6 20 V8 L8.5 5 L11 8 V20 Z M13 20 V8 L15.5 5 L18 8 V20 Z" ' + S + '/><path d="M4 20 H20" ' + S + '/>'
    },
    "mesopotamian-religion": {
      name: "Eight-pointed star",
      kind: "historical",
      note: "The eight-pointed star was a symbol of the goddess Ishtar (Inanna) in Mesopotamia.",
      svg: '<polygon points="' + star(8, 9, 3.6, 12, 12) + '" ' + F + '/>'
    },
    "egyptian-religion": {
      name: "Ankh",
      kind: "historical",
      note: "The ankh, the Egyptian hieroglyph for life, was carried by deities in Egyptian art.",
      svg: '<path d="M12 10.5 C8.5 10.5 8 4 12 4 C16 4 15.5 10.5 12 10.5 Z" ' + S + '/><path d="M12 10.5 V21 M6.5 13 H17.5" ' + S + '/>'
    },
    "canaanite-religion": {
      name: "Bull horns",
      kind: "neutral",
      note: "A neutral marker: the bull was associated with the Canaanite gods El and Baal, but it was not a formal emblem of the religion.",
      svg: '<path d="M4 6 C4 13 7 16 10 16 M20 6 C20 13 17 16 14 16" ' + S + '/><path d="M9 14.5 C9 19 15 19 15 14.5 C15 12.5 9 12.5 9 14.5 Z" ' + S + '/>'
    },
    "phoenician-religion": {
      name: "Sign of Tanit",
      kind: "historical",
      note: "The sign of Tanit is common on Punic stelae, especially at Carthage. It is a later Phoenician-Punic symbol rather than an emblem of all Phoenician city cults.",
      svg: '<circle cx="12" cy="5.5" r="2.5" ' + S + '/><path d="M5 10 H19" ' + S + '/><path d="M12 10 L7.5 20 H16.5 Z" ' + S + '/>'
    },
    "indo-iranian-religion": {
      name: "Ritual fire",
      kind: "neutral",
      note: "A neutral marker for the fire ritual shared by early Indian and Iranian traditions. No emblem is known.",
      svg: '<path d="M12 3 C14 7 17 8.5 17 13 A5 5 0 0 1 7 13 C7 10.5 8.5 9.5 9.5 8 C9.8 10 10.8 10.5 11.2 10 C11 7.5 11.2 5.5 12 3 Z" ' + S + '/><path d="M6 20 H18" ' + S + '/>'
    },
    "zoroastrianism": {
      name: "Faravahar",
      kind: "conventional",
      note: "The faravahar, a winged disc with a figure, is the best-known modern symbol of Zoroastrianism. It comes from ancient Near Eastern winged-disc imagery, and its exact ancient meaning is debated.",
      svg: '<path d="M9 9.5 C6.5 8.2 3.5 8.2 1.5 9.8 L4 10.4 L2.2 11.8 L5 11.8 L3.8 13.4 L9.5 12 Z" ' + F + '/>' +
        '<path d="M15 9.5 C17.5 8.2 20.5 8.2 22.5 9.8 L20 10.4 L21.8 11.8 L19 11.8 L20.2 13.4 L14.5 12 Z" ' + F + '/>' +
        '<circle cx="12" cy="5" r="2.3" ' + F + '/>' +
        '<path d="M10.2 7.6 H13.8 L14.4 13 H9.6 Z" ' + F + '/>' +
        '<circle cx="12" cy="13.6" r="2.4" ' + S + '/>' +
        '<path d="M9.8 15.2 C7.5 16.2 5.5 18 4 21 L8.6 18.6 L12 17.2 L15.4 18.6 L20 21 C18.5 18 16.5 16.2 14.2 15.2 Z" ' + F + '/>'
    },
    "arabian-religion": {
      name: "Crescent moon",
      kind: "neutral",
      note: "A neutral marker referring to the moon and astral deities worshipped in parts of pre-Islamic Arabia. It is not a known emblem of Arabian religion as a whole.",
      svg: '<path d="M15 3.5 A8.5 8.5 0 1 0 15 20.5 A6.8 6.8 0 1 1 15 3.5 Z" ' + S + '/>'
    },
    "israelite-religion": {
      name: "Menorah",
      kind: "historical",
      note: "The seven-branched menorah stood in the Jerusalem Temple. It is one of the oldest Jewish symbols.",
      svg: menorah()
    },
    "judaism": {
      name: "Menorah",
      kind: "historical",
      note: "The seven-branched menorah of the Second Temple, later a common Jewish symbol.",
      svg: menorah()
    },
    "samaritanism": {
      name: "Menorah",
      kind: "historical",
      note: "Samaritans also use the menorah as a religious symbol. The drawing here is the same as for Judaism.",
      svg: menorah()
    },
    "rabbinic-judaism": {
      name: "Menorah",
      kind: "historical",
      note: "The menorah appears in late antique synagogues and Jewish art of the rabbinic period.",
      svg: menorah()
    },
    "karaite-judaism": {
      name: "Menorah",
      kind: "conventional",
      note: "Karaite Judaism has no separate widely recognised emblem. The menorah is used here as a shared Jewish symbol.",
      svg: menorah()
    },
    "hasidic-judaism": {
      name: "Star of David",
      kind: "conventional",
      note: "The Star of David became a widely recognised Jewish symbol in the modern period. It is used here for modern Jewish movements.",
      svg: starOfDavid()
    },
    "reform-judaism": {
      name: "Star of David",
      kind: "conventional",
      note: "The Star of David became a widely recognised Jewish symbol in the modern period. Reform congregations also use it.",
      svg: starOfDavid()
    },
    "conservative-judaism": {
      name: "Star of David",
      kind: "conventional",
      note: "The Star of David is used here as a conventional modern Jewish symbol.",
      svg: starOfDavid()
    },
    "orthodox-judaism": {
      name: "Star of David",
      kind: "conventional",
      note: "The Star of David is used here as a conventional modern Jewish symbol.",
      svg: starOfDavid()
    },
    "christianity": {
      name: "Cross",
      kind: "historical",
      note: "The cross became the central Christian symbol in late antiquity.",
      svg: cross()
    },
    "church-of-the-east": {
      name: "East Syriac cross",
      kind: "conventional",
      note: "The Church of the East uses a cross without a figure, often with flared or budded arms and sometimes with pearls. The drawing is simplified.",
      svg: '<path d="M12 4 V20 M5 11 H19" ' + S + '/><circle cx="12" cy="3.5" r="1.2" ' + F + '/><circle cx="12" cy="20.5" r="1.2" ' + F + '/><circle cx="4" cy="11" r="1.2" ' + F + '/><circle cx="20" cy="11" r="1.2" ' + F + '/>'
    },
    "oriental-orthodoxy": {
      name: "Cross with flared arms",
      kind: "conventional",
      note: "Oriental Orthodox churches use many cross forms, often with flared or decorated arms. This is a simplified conventional form.",
      svg: '<path d="M12 3 V21 M4 12 H20" ' + S + '/><path d="M10 3 H14 M10 21 H14 M4 10 V14 M20 10 V14" ' + S + '/>'
    },
    "eastern-orthodoxy": {
      name: "Orthodox cross",
      kind: "conventional",
      note: "The Eastern Orthodox cross with three bars, the lowest slanted.",
      svg: '<path d="M12 2.5 V21.5 M8 6.5 H16 M5.5 10.5 H18.5 M8.5 18 L15.5 15.5" ' + S + '/>'
    },
    "roman-catholic": {
      name: "Latin cross",
      kind: "conventional",
      note: "The Latin cross, with a longer lower arm.",
      svg: '<path d="M12 2.5 V21.5 M6.5 8 H17.5" ' + S + '/>'
    },
    "lutheranism": {
      name: "Luther rose",
      kind: "historical",
      note: "The Luther rose, designed for Martin Luther: a cross in a heart, set in a rose.",
      svg: '<circle cx="12" cy="12" r="9" ' + S + '/><path d="M12 15.5 C8 12.5 7.5 9.5 9.5 8.5 C10.8 7.9 12 9 12 9.6 C12 9 13.2 7.9 14.5 8.5 C16.5 9.5 16 12.5 12 15.5 Z" ' + S + '/><path d="M12 9.8 V14 M10.3 11.4 H13.7" stroke="#1d1b16" stroke-width="1.1" fill="none"/>'
    },
    "reformed-christianity": {
      name: "Burning bush",
      kind: "conventional",
      note: "The burning bush, with the motto 'nec tamen consumebatur', is used by several Reformed and Presbyterian churches. It is not used by every Reformed church.",
      svg: '<path d="M12 21 V13 M12 15 L8 11 M12 14 L16 10 M12 17 L7.5 15 M12 17 L16.5 15" ' + S + '/><path d="M8 11 C6 8 8 5 9.5 6.5 C9 4 12 2.5 12.5 5 C14 3.5 17 5.5 15.5 8 C17.5 8.5 16.5 11.5 14.5 11" ' + S + '/>'
    },
    "anglicanism": {
      name: "Compass rose",
      kind: "conventional",
      note: "The compass rose is the modern symbol of the Anglican Communion, adopted in the 20th century.",
      svg: '<circle cx="12" cy="12" r="8.5" ' + S + '/><polygon points="12,4.5 13.6,10.4 12,12 10.4,10.4" ' + F + '/><polygon points="12,19.5 13.6,13.6 12,12 10.4,13.6" ' + F + '/><polygon points="4.5,12 10.4,10.4 12,12 10.4,13.6" ' + F + '/><polygon points="19.5,12 13.6,10.4 12,12 13.6,13.6" ' + F + '/>'
    },
    "anabaptism": {
      name: "Water drops",
      kind: "neutral",
      note: "A neutral marker referring to believers' baptism. Anabaptism has no single historical emblem.",
      svg: '<path d="M12 3.5 C12 3.5 6.5 10.5 6.5 14.5 A5.5 5.5 0 0 0 17.5 14.5 C17.5 10.5 12 3.5 12 3.5 Z" ' + S + '/><path d="M9.5 14.5 A2.5 2.5 0 0 0 12 17" ' + S + '/>'
    },
    "manichaeism": {
      name: "Light and darkness",
      kind: "neutral",
      note: "A neutral marker for Manichaean dualism of light and darkness. No single emblem of the religion is used here.",
      svg: '<circle cx="12" cy="12" r="8.5" ' + S + '/><path d="M12 3.5 A8.5 8.5 0 0 1 12 20.5 Z" ' + F + '/>'
    },
    "islam": {
      name: "Crescent and star",
      kind: "conventional",
      note: "The crescent and star became widely associated with Islam in the Ottoman period. It was not a symbol of early Islam.",
      svg: crescentStar('<polygon points="' + star(5, 3.2, 1.4, 16.8, 12) + '" ' + F + '/>')
    },
    "sunni-islam": {
      name: "Crescent and star",
      kind: "conventional",
      note: "A conventional modern symbol associated with Islam, used here for Sunni Islam.",
      svg: crescentStar('<polygon points="' + star(5, 3.2, 1.4, 16.8, 12) + '" ' + F + '/>')
    },
    "shia-islam": {
      name: "Crescent and star",
      kind: "conventional",
      note: "A conventional modern symbol associated with Islam. Shia Islam has no single universally used emblem distinct from this.",
      svg: crescentStar('<polygon points="' + star(5, 3.2, 1.4, 16.8, 12) + '" ' + F + '/>')
    },
    "ibadi-islam": {
      name: "Crescent and star",
      kind: "conventional",
      note: "A conventional modern symbol associated with Islam, used here for Ibadi Islam.",
      svg: crescentStar('<polygon points="' + star(5, 3.2, 1.4, 16.8, 12) + '" ' + F + '/>')
    },
    "sufism": {
      name: "Eight-pointed star",
      kind: "neutral",
      note: "A neutral geometric marker. Sufi orders use various emblems, and there is no single Sufi symbol.",
      svg: '<polygon points="' + star(8, 9, 5.2, 12, 12) + '" ' + S + '/><circle cx="12" cy="12" r="2" ' + S + '/>'
    },
    "druze": {
      name: "Five-coloured star",
      kind: "conventional",
      note: "The five-pointed star in green, red, yellow, blue and white represents the five cosmic principles of the Druze faith. It became a community emblem in the 20th century.",
      svg: '<polygon points="' + star(5, 9.2, 3.8, 12, 12.6) + '" fill="#ffffff" stroke="#1d1b16" stroke-width="1.2"/>' +
        '<path d="M12 3.4 L14 9 L12 12.6 Z" fill="#2e8b57"/><path d="M20.7 9.8 L15.2 10.4 L12 12.6 Z" fill="#c62828"/>' +
        '<path d="M17.4 20.1 L14.2 15.4 L12 12.6 Z" fill="#f2c230"/><path d="M6.6 20.1 L9.8 15.4 L12 12.6 Z" fill="#2f5fb3"/>' +
        '<path d="M3.3 9.8 L8.8 10.4 L12 12.6 Z" fill="#f4f4f4" stroke="#999" stroke-width="0.3"/>'
    },
    "bahai-faith": {
      name: "Nine-pointed star",
      kind: "conventional",
      note: "The nine-pointed star is the best-known symbol of the Baha'i Faith.",
      svg: '<polygon points="' + star(9, 9.2, 5.6, 12, 12) + '" ' + S + '/>'
    }
  };

  window.RELIGION_SYMBOLS = symbols;
})();
