// accent agent field guide: turn ```agent fences into terminal windows, and
// add a copy button to every other code block. No dependencies.
//
// Line roles in an `agent` fence:
//   #! title | stat | +good stat | !bad stat   the window title bar (first line only)
//   $ command \                                a command (continues while a line ends in \)
//   [tool] / [approval needed] / [done]        the lines that accent agent prints
//   [question] / [note] / [thought]            a question of the model, a note of the
//                                              agent, the seconds that the model thought
//   indented lines after [approval needed] call  the preview of the call: a diff
//   the line after [approval needed] reply with  what you type (approve, deny, or steering)
//   # text                                     a note from the guide, not terminal output
//   …                                          lines left out of a long answer
(function () {
  function span(cls, text) {
    var s = document.createElement('span');
    s.className = cls;
    s.textContent = text;
    return s;
  }

  function tagged(cls, tag, rest) {
    var s = document.createElement('span');
    s.className = 'ln ' + cls;
    s.appendChild(span('tag', tag));
    s.appendChild(document.createTextNode(rest));
    return s;
  }

  // One line of the approval preview. The lines keep their indent; a diff
  // line is coloured by its first character after the indent.
  function previewLine(line, first) {
    var body = line.slice(2);
    if (body.trim() === '…' || body.trim() === '...') return span('ln ln-cut', '· · ·');
    var cls = 'ln ln-preview';
    if (first || /^(file|lines): /.test(body) || /^(set|remove) /.test(body) || /^(\+\+\+|---) /.test(body)) cls += ' meta';
    else if (body.indexOf('@@') === 0) cls += ' hunk';
    else if (body.charAt(0) === '+') cls += ' add';
    else if (body.charAt(0) === '-') cls += ' del';
    return span(cls, line);
  }

  function copyButton(pre, getText) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'copy-btn';
    b.textContent = 'copy';
    b.addEventListener('click', function () {
      navigator.clipboard.writeText(getText()).then(function () {
        b.textContent = 'copied';
        b.classList.add('done');
        setTimeout(function () { b.textContent = 'copy'; b.classList.remove('done'); }, 1400);
      });
    });
    pre.appendChild(b);
  }

  function terminal(code) {
    var pre = code.parentElement;
    var lines = code.textContent.replace(/\n$/, '').split('\n');
    var title = 'accent agent';
    var stats = [];
    if (lines.length && lines[0].indexOf('#!') === 0) {
      var parts = lines.shift().slice(2).split('|').map(function (p) { return p.trim(); });
      title = parts.shift() || title;
      stats = parts.filter(Boolean);
    }

    var out = document.createElement('code');
    var commands = [];
    var inCmd = false;
    var expectReply = false;
    var inPreview = false;
    var firstPreview = false;
    lines.forEach(function (line) {
      var el;
      if (inPreview && line.indexOf('  ') !== 0) inPreview = false;
      if (inPreview) {
        el = previewLine(line, firstPreview);
        firstPreview = false;
      } else if (inCmd || line.indexOf('$ ') === 0) {
        el = document.createElement('span');
        el.className = 'ln ln-cmd';
        if (!inCmd) {
          el.appendChild(span('prompt', '$ '));
          line = line.slice(2);
        }
        el.appendChild(document.createTextNode(line));
        commands.push(line);
        inCmd = /\\$/.test(line);
      } else if (expectReply && !/^\[(tool|approval needed|question|note|thought|thinking|done|resume)\]/.test(line)) {
        el = span('ln ln-you' + (line.indexOf('deny ') === 0 ? ' deny' : ''), line);
        expectReply = false;
      } else if (line.indexOf('[tool]') === 0) {
        expectReply = false;
        el = tagged('ln-tool', '[tool]', line.slice(6));
      } else if (line.indexOf('[approval needed]') === 0) {
        el = tagged('ln-pause', '[approval needed]', line.slice(17));
        // 0.30 prints `call <id>` and the preview first, then the line
        // with the replies. Older transcripts have only the reply line.
        expectReply = line.indexOf('reply with:') !== -1;
        inPreview = firstPreview = !expectReply;
      } else if (line.indexOf('[question]') === 0) {
        el = tagged('ln-pause', '[question]', line.slice(10));
        expectReply = true;
      } else if (line.indexOf('[note]') === 0) {
        el = tagged('ln-warn', '[note]', line.slice(6));
      } else if (line.indexOf('[thought]') === 0 || line.indexOf('[thinking]') === 0) {
        var t = line.indexOf('[thought]') === 0 ? '[thought]' : '[thinking]';
        el = tagged('ln-think', t, line.slice(t.length));
      } else if (line.indexOf('[done]') === 0) {
        el = tagged('ln-done', '[done]', line.slice(6));
      } else if (line.indexOf('[resume]') === 0) {
        el = tagged('ln-tool', '[resume]', line.slice(8));
      } else if (line.indexOf('# ') === 0 || line === '#') {
        el = span('ln ln-note', line);
      } else if (line.trim() === '…' || line.trim() === '...') {
        el = span('ln ln-cut', '· · ·');
      } else {
        el = span('ln ln-text', line);
      }
      out.appendChild(el);
    });

    var term = document.createElement('div');
    term.className = 'term';
    var bar = document.createElement('div');
    bar.className = 'term-bar';
    var dots = document.createElement('span');
    dots.className = 'term-dots';
    for (var d = 0; d < 3; d++) dots.appendChild(document.createElement('i'));
    bar.appendChild(dots);
    bar.appendChild(span('term-title', title));
    stats.forEach(function (s) {
      var cls = 'term-stat';
      if (s[0] === '+') { cls += ' good'; s = s.slice(1).trim(); }
      else if (s[0] === '!') { cls += ' bad'; s = s.slice(1).trim(); }
      bar.appendChild(span(cls, s));
    });
    term.appendChild(bar);

    var newPre = document.createElement('pre');
    newPre.appendChild(out);
    term.appendChild(newPre);
    if (commands.length) {
      copyButton(newPre, function () { return commands.join('\n'); });
    }
    pre.replaceWith(term);
  }

  // ```worddiff fences: [-removed-] and {+added+} from git diff --word-diff.
  document.querySelectorAll('pre > code.language-worddiff').forEach(function (code) {
    var text = code.textContent;
    var re = /\[-([\s\S]*?)-\]|\{\+([\s\S]*?)\+\}/g;
    var out = document.createDocumentFragment();
    var last = 0;
    var m;
    while ((m = re.exec(text))) {
      out.appendChild(document.createTextNode(text.slice(last, m.index)));
      out.appendChild(m[1] !== undefined ? span('wd-del', m[1]) : span('wd-add', m[2]));
      last = re.lastIndex;
    }
    out.appendChild(document.createTextNode(text.slice(last)));
    code.textContent = '';
    code.appendChild(out);
  });

  document.querySelectorAll('pre > code.language-agent').forEach(terminal);
  document.querySelectorAll('pre > code').forEach(function (code) {
    if (code.classList.contains('language-agent')) return;
    var pre = code.parentElement;
    if (pre.closest('.term')) return;
    copyButton(pre, function () { return code.textContent; });
  });

  // A link to a heading stops below the sticky header, so measure its
  // height instead of guessing. Up to 780px the header is not sticky, and
  // the CSS does not use the height.
  var header = document.querySelector('.site-header');
  if (header && window.ResizeObserver) {
    new ResizeObserver(function () {
      document.documentElement.style.setProperty('--header-h', header.offsetHeight + 'px');
    }).observe(header);
  }
})();
