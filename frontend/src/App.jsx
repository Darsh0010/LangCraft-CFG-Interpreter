import AstGraph from './AstGraph'
import { useState } from 'react'
import Editor, { loader } from '@monaco-editor/react'
import * as monaco from 'monaco-editor'
import EditorWorker from 'monaco-editor/esm/vs/editor/editor.worker.js?worker'

import {
  Play,
  Code2,
  Terminal,
  ScanSearch,
  GitBranch,
  BookOpen,
  RotateCcw
} from 'lucide-react'

import './App.css'

self.MonacoEnvironment = {
  getWorker() {
    return new EditorWorker()
  }
}

loader.config({ monaco })

const examples = {
  Arithmetic: `let a = 10;
let b = 20;
let result = a + b;
print(result);`,

  'If Else': `let x = 25;

if (x > 10) {
    print(100);
} else {
    print(0);
}`,

  'While Loop': `let x = 1;

while (x <= 5) {
    print(x);
    x = x + 1;
}`,

  'Syntax Error': `let x = 10
print(x);`
}

const grammar = `Program → Statement*

Statement → Declaration
          | Assignment
          | Print
          | IfStatement
          | WhileStatement

Declaration → "let" ID "=" Expression ";"

Assignment → ID "=" Expression ";"

Print → "print" "(" Expression ")" ";"

IfStatement → "if" "(" Condition ")" Block
              ["else" Block]

WhileStatement → "while" "(" Condition ")" Block

Block → "{" Statement* "}"

Condition → Expression RelOp Expression

RelOp → "==" | "!=" | "<" | ">" | "<=" | ">="

Expression → Term (("+" | "-") Term)*

Term → Factor (("*" | "/") Factor)*

Factor → NUMBER | ID | "(" Expression ")"`

function configureLanguage(monacoInstance) {
  if (
    monacoInstance.languages.getLanguages()
      .some(language => language.id === 'langcraft')
  ) {
    return
  }

  monacoInstance.languages.register({
    id: 'langcraft'
  })

  monacoInstance.languages.setMonarchTokensProvider(
    'langcraft',
    {
      tokenizer: {
        root: [
          [/\b(let|print|if|else|while)\b/, 'keyword'],
          [/\d+(\.\d+)?/, 'number'],
          [/[a-zA-Z_][a-zA-Z0-9_]*/, 'identifier'],
          [/==|!=|<=|>=|[+\-*/=<>]/, 'operator'],
          [/[{}()]/, '@brackets'],
          [/;/, 'delimiter']
        ]
      }
    }
  )
}

function TreeNode({ value, label }) {
  if (value === null || typeof value !== 'object') {
    return (
      <div className="tree-leaf">
        {label}: {String(value)}
      </div>
    )
  }

  return (
    <details open className="tree-node">

      <summary>
        {value.type || label || 'Node'}
      </summary>

      {Object.entries(value)
        .filter(([key]) => key !== 'type')
        .map(([key, child]) => (
          <TreeNode
            key={key}
            label={key}
            value={child}
          />
        ))}

    </details>
  )
}

function App() {

  const [code, setCode] = useState(examples.Arithmetic)
  const [output, setOutput] = useState([])
  const [tokens, setTokens] = useState([])
  const [ast, setAst] = useState(null)
  const [derivation, setDerivation] = useState([])
  const [variables, setVariables] = useState({})
  const [steps, setSteps] = useState(0)

  const [error, setError] = useState('')
  const [status, setStatus] = useState('Ready')
  const [busy, setBusy] = useState(false)
  const [tab, setTab] = useState('output')

  function resetResults() {
  setOutput([])
  setTokens([])
  setAst(null)
  setDerivation([])
  setVariables({})
  setSteps(0)
  setError('')
  setStatus('Ready')
}

  async function request(endpoint) {

    const response = await fetch(`/api/${endpoint}`, {
      method: 'POST',

      headers: {
        'Content-Type': 'application/json'
      },

      body: JSON.stringify({ code })
    })

    if (!response.ok) {
      throw new Error(
        `Server error: ${response.status}`
      )
    }

    return response.json()
  }

  async function processCode(runProgram) {

    resetResults()
    setBusy(true)
    setStatus('Processing...')

    try {

      const analysis = await request('analyze')

      if (!analysis.success) {
        throw new Error(analysis.error)
      }

      setTokens(analysis.tokens)
      setAst(analysis.ast)
      setDerivation(analysis.derivation || [])

      if (runProgram) {

        const result = await request('run')

        if (!result.success) {
          throw new Error(result.error)
        }

        setOutput(result.output)
        setVariables(result.variables)
        setSteps(result.steps)

        setStatus('Execution successful')
        setTab('output')

      } else {

        setStatus('Syntax accepted')
        setTab('tokens')
      }

    } catch (err) {

      setError(err.message)
      setStatus('Error')
      setTab('output')

    } finally {

      setBusy(false)
    }
  }

  return (
    <div className="app">

      <header className="header">

        <div className="brand">
          <Code2 size={32} />

          <div>
            <h1>LangCraft</h1>
            <p>CFG Programming Language Interpreter</p>
          </div>
        </div>

        <span className="version">v1.0.0</span>

      </header>

      <div className="toolbar">

        <select
          disabled={busy}
          value=""
          onChange={event => {
            if (event.target.value) {
              setCode(examples[event.target.value])
              resetResults()
            }
          }}
        >
          <option value="">Load example</option>

          {Object.keys(examples).map(name => (
            <option key={name} value={name}>
              {name}
            </option>
          ))}

        </select>

        <button
          disabled={busy}
          onClick={() => {
            setCode(examples.Arithmetic)
            resetResults()
          }}
        >
          <RotateCcw size={16} />
          Reset
        </button>

        <button
          disabled={busy}
          onClick={() => processCode(false)}
        >
          <ScanSearch size={16} />
          Analyze
        </button>

        <button
          className="run-button"
          disabled={busy}
          onClick={() => processCode(true)}
        >
          <Play size={16} />
          {busy ? 'Processing...' : 'Run Code'}
        </button>

      </div>

      <main className="workspace">

        <section className="panel editor-panel">

          <div className="panel-heading">
            <Code2 size={18} />
            <span>main.lc</span>
          </div>

          <Editor
            height="520px"
            language="langcraft"
            theme="vs"
            value={code}
            beforeMount={configureLanguage}
            onChange={value => {
              setCode(value || '')
              resetResults()
            }}
            options={{
              fontSize: 16,
              minimap: { enabled: false },
              automaticLayout: true,
              padding: { top: 16 },
              readOnly: busy,
              wordWrap: 'on'
            }}
          />

        </section>

        <section className="panel results-panel">

          <div className="tabs">

            <button
              className={tab === 'output' ? 'active' : ''}
              onClick={() => setTab('output')}
            >
              <Terminal size={16} /> Output
            </button>

            <button
              className={tab === 'tokens' ? 'active' : ''}
              onClick={() => setTab('tokens')}
            >
              <ScanSearch size={16} /> Tokens
            </button>

            <button
              className={tab === 'ast' ? 'active' : ''}
              onClick={() => setTab('ast')}
            >
              <GitBranch size={16} /> AST
            </button>

            <button
              className={tab === 'grammar' ? 'active' : ''}
              onClick={() => setTab('grammar')}
            >
              <BookOpen size={16} /> CFG
            </button>

          </div>

          <div className="result-content">

            {tab === 'output' && (
              <>

                <div className="console">

                  {error ? (
                    <pre className="error">{error}</pre>
                  ) : output.length ? (
                    <pre>{output.join('\n')}</pre>
                  ) : (
                    <p>Run your code to view output.</p>
                  )}

                </div>

                <h3>Variables</h3>

                {Object.keys(variables).length ? (
                  <table>
                    <thead>
                      <tr>
                        <th>Name</th>
                        <th>Value</th>
                      </tr>
                    </thead>
                    <tbody>
                      {Object.entries(variables).map(
                        ([name, value]) => (
                          <tr key={name}>
                            <td>{name}</td>
                            <td>{String(value)}</td>
                          </tr>
                        )
                      )}
                    </tbody>
                  </table>
                ) : (
                  <p>No variables to display.</p>
                )}

                <p>Execution steps: {steps}</p>

              </>
            )}

            {tab === 'tokens' && (
              tokens.length ? (
                <table>
                  <thead>
                    <tr>
                      <th>Type</th>
                      <th>Value</th>
                      <th>Line</th>
                      <th>Column</th>
                    </tr>
                  </thead>

                  <tbody>
                    {tokens.map((token, index) => (
                      <tr key={index}>
                        <td>{token.type}</td>
                        <td>{token.value}</td>
                        <td>{token.line}</td>
                        <td>{token.column}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p>Analyze the code to generate tokens.</p>
              )
            )}

            {tab === 'ast' && (
  ast ? (
    <>
      <AstGraph ast={ast} />

      <h3>Detailed Syntax Tree</h3>

      <TreeNode value={ast} label="Program" />
    </>
  ) : (
    <p>No syntax tree generated yet.</p>
  )
)}
            {tab === 'grammar' && (
  <>
    <h3>Context-Free Grammar</h3>

    <pre className="grammar">
      {grammar}
    </pre>

    <h3>Production Rule Trace</h3>

    {derivation.length > 0 ? (
      <table>
        <thead>
          <tr>
            <th>Step</th>
            <th>Production Rule</th>
            <th>Token</th>
            <th>Line</th>
          </tr>
        </thead>

        <tbody>
          {derivation.map(item => (
            <tr key={item.step}>
              <td>{item.step}</td>
              <td>{item.rule}</td>
              <td>{item.token}</td>
              <td>{item.line}</td>
            </tr>
          ))}
        </tbody>
      </table>
    ) : (
      <p>Analyze code to generate production rules.</p>
    )}
  </>
)}

          </div>

        </section>

      </main>

      <footer className="status-bar">

        <span>Status: {status}</span>
        <span>Tokens: {tokens.length}</span>
        <span>Steps: {steps}</span>
        <span>LangCraft • CFG Interpreter</span>

      </footer>

    </div>
  )
}

export default App