import { HighlightStyle, syntaxHighlighting } from '@codemirror/language'
import { EditorView } from '@codemirror/view'
import { tags as t } from '@lezer/highlight'

/* 代码块配色跟随应用的亮 / 暗主题；颜色变量定义在 styles/milkdown-typora.css */
const highlightStyle = HighlightStyle.define([
  {
    tag: [t.comment, t.lineComment, t.blockComment, t.docComment],
    color: 'var(--pm-code-comment)',
    fontStyle: 'italic',
  },
  {
    tag: [
      t.keyword,
      t.operatorKeyword,
      t.controlKeyword,
      t.definitionKeyword,
      t.moduleKeyword,
      t.modifier,
      t.self,
    ],
    color: 'var(--pm-code-keyword)',
  },
  {
    tag: [t.string, t.special(t.string), t.regexp, t.character, t.attributeValue],
    color: 'var(--pm-code-string)',
  },
  {
    tag: [t.number, t.integer, t.float, t.bool, t.null, t.atom],
    color: 'var(--pm-code-number)',
  },
  {
    tag: [t.function(t.variableName), t.function(t.propertyName), t.labelName],
    color: 'var(--pm-code-function)',
  },
  {
    tag: [t.typeName, t.className, t.namespace],
    color: 'var(--pm-code-type)',
  },
  {
    tag: [t.propertyName, t.attributeName],
    color: 'var(--pm-code-property)',
  },
  {
    tag: [t.variableName, t.name],
    color: 'var(--pm-code-variable)',
  },
  {
    tag: [t.operator, t.punctuation, t.separator, t.bracket],
    color: 'var(--pm-code-operator)',
  },
  {
    tag: [t.meta, t.annotation, t.processingInstruction, t.documentMeta],
    color: 'var(--pm-code-meta)',
  },
  {
    tag: [t.link, t.url],
    color: 'var(--pm-code-link)',
    textDecoration: 'underline',
  },
  {
    tag: t.heading,
    color: 'var(--pm-code-heading)',
    fontWeight: 'bold',
  },
  {
    tag: t.emphasis,
    fontStyle: 'italic',
  },
  {
    tag: t.strong,
    fontWeight: 'bold',
  },
  {
    tag: t.strikethrough,
    textDecoration: 'line-through',
  },
])

export const milkdownCodeTheme = [
  EditorView.theme({
    '&': {
      backgroundColor: 'transparent',
      color: 'var(--pm-code-text)',
    },
    '.cm-content': {
      caretColor: 'var(--pm-code-text)',
      fontFamily: 'var(--font-mono)',
    },
    '.cm-scroller': {
      fontFamily: 'var(--font-mono)',
    },
    '.cm-gutters': {
      display: 'none',
    },
    '.cm-activeLine, .cm-activeLineGutter': {
      backgroundColor: 'transparent',
    },
    '.cm-selectionBackground, &.cm-focused .cm-selectionBackground, ::selection': {
      backgroundColor: 'var(--selection)',
    },
  }),
  syntaxHighlighting(highlightStyle),
]
