import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const github = 'https://github.com/narayanmohonto2456-afk'
const linkedin = 'https://www.linkedin.com/in/narayan-mohanta-python/'
const api = (import.meta.env.VITE_API_BASE || '').replace(/\/$/, '')
const example = {
  title: 'DOC: Correct the typo in the installation guide',
  description: 'The documentation example links to the wrong reference page.',
}
const chapters = [
  { id: 'home', label: 'Home' },
  { id: 'work', label: 'Projects' },
  { id: 'lab', label: 'ML lab' },
  { id: 'connect', label: 'Connect' },
]

async function request(path, options) {
  const response = await fetch(`${api}${path}`, options)
  if (!response.ok) throw new Error(`Request failed (${response.status})`)
  return response.json()
}

function Landscape({ scene }) {
  return (
    <div className={`landscape landscape-${scene}`} aria-hidden="true">
      <div className="landscape-art" />
      <div className="landscape-haze" />
      {scene === 'summit' && <div className="hero-orbits"><i /></div>}
      {scene === 'summit' && <div className="flock">
        <i /><i /><i /><i /><i />
      </div>}
    </div>
  )
}

function Hero() {
  function moveArtwork(event) {
    if (!window.matchMedia('(hover: hover) and (prefers-reduced-motion: no-preference)').matches) return
    const hero = event.currentTarget
    const bounds = hero.getBoundingClientRect()
    hero.style.setProperty('--pointer-x', `${((event.clientX - bounds.left) / bounds.width - 0.5) * 26}px`)
    hero.style.setProperty('--pointer-y', `${((event.clientY - bounds.top) / bounds.height - 0.5) * 18}px`)
  }

  return (
    <section className="hero scroll-scene" id="home" onPointerMove={moveArtwork} onPointerLeave={(event) => {
      event.currentTarget.style.removeProperty('--pointer-x')
      event.currentTarget.style.removeProperty('--pointer-y')
    }}>
      <Landscape scene="summit" />
      <div className="frame hero-inner">
        <div className="hero-copy">
          <h1>Narayan<br />Mohanta.</h1>
          <p>Python APIs and applied machine learning.</p>
          <div className="actions">
            <a className="button primary" href="#work">Browse projects</a>
            <a className="text-link" href="#lab">Try the classifier</a>
          </div>
        </div>
        <div className="character" aria-hidden="true">
          <img src="/engineer.png" alt="" fetchPriority="high" />
        </div>
      </div>
    </section>
  )
}

function Projects() {
  const [repositories, setRepositories] = useState(null)
  const [failed, setFailed] = useState(false)
  const [attempt, setAttempt] = useState(0)
  const [expanded, setExpanded] = useState(false)

  useEffect(() => {
    const controller = new AbortController()
    request('/api/github/repos', { signal: controller.signal })
      .then((repos) => setRepositories(repos.filter((repo) => repo.language?.toLowerCase() !== 'html')))
      .catch((error) => { if (error.name !== 'AbortError') setFailed(true) })
    return () => controller.abort()
  }, [attempt])

  return (
    <section id="work">
      <div className="project-scene scroll-scene">
        <Landscape scene="falls" />
        <div className="frame project-intro">
          <div className="reveal">
            <h2>Projects</h2>
            <a className="text-link" href="#repositories">Browse repositories</a>
          </div>
        </div>
      </div>
      <div className="frame content" id="repositories">
      {failed ? <div className="notice"><p>Projects couldn’t load from the API.</p><button className="button secondary" onClick={() => { setFailed(false); setAttempt(attempt + 1) }}>Retry</button><a className="text-link" href={`${github}?tab=repositories`}>Browse on GitHub</a></div>
        : repositories === null ? <p role="status" className="notice">Loading GitHub projects…</p>
        : repositories.length === 0 ? <p className="notice">There are no matching projects to show yet.</p>
        : <ul className="project-list">
          {(expanded ? repositories : repositories.slice(0, 6)).map((repo, index) => (
            <li key={repo.id} style={{ '--delay': `${Math.min(index, 5) * 65}ms` }}>
              <a href={repo.html_url} className="project">
                <div><h3>{repo.name}</h3>{repo.description && <p>{repo.description}</p>}</div>
                <div className="project-meta">{repo.language && <span>{repo.language}</span>}{repo.stargazers_count > 0 && <span>{repo.stargazers_count} ★</span>}<span aria-hidden="true">↗</span></div>
              </a>
            </li>
          ))}
        </ul>}
      {repositories?.length > 6 && <button className="button secondary more" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>{expanded ? 'Show fewer projects' : 'Show all projects'}</button>}
      </div>
    </section>
  )
}

function Classifier() {
  const [issue, setIssue] = useState({ title: '', description: '' })
  const [result, setResult] = useState(null)
  const [pending, setPending] = useState(false)
  const [failed, setFailed] = useState(false)

  async function submit(event) {
    event.preventDefault()
    const title = issue.title.trim()
    if (!title || pending) return
    setPending(true)
    setFailed(false)
    setResult(null)
    try {
      const prediction = await request('/api/ml/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...issue, title }),
      })
      setResult(prediction)
    } catch {
      setFailed(true)
    } finally {
      setPending(false)
    }
  }

  return (
    <section className="lab scroll-scene" id="lab">
      <Landscape scene="cavern" />
      <div className="frame lab-layout">
        <div className="reveal">
          <h2>Issue classifier</h2>
          <p>Paste a GitHub issue to see whether the model suggests a bug, feature request, or documentation label.</p>
          <p className="model-note">Trained on public issues with TF-IDF and logistic regression.</p>
        </div>
        <form onSubmit={submit}>
          <fieldset disabled={pending}>
            <label htmlFor="title">Issue title</label>
            <input id="title" required maxLength={300} placeholder="What happened?" value={issue.title} onChange={(event) => setIssue({ ...issue, title: event.target.value })} />
            <label htmlFor="description">Description <span>(optional)</span></label>
            <textarea id="description" rows={4} maxLength={12000} value={issue.description} onChange={(event) => setIssue({ ...issue, description: event.target.value })} />
            <div className="actions">
              <button className="button primary" disabled={!issue.title.trim()}>{pending ? 'Classifying…' : 'Classify issue'}</button>
              <button type="button" className="button secondary" onClick={() => { setIssue(example); setResult(null); setFailed(false) }}>Use an example</button>
            </div>
          </fieldset>
          <div className="feedback" aria-live="polite" aria-atomic="true">
            {pending && <div className="prediction-pending">
              <p>Reading issue text…</p>
              <div className="python-prompt" aria-hidden="true">
                <code><span>&gt;&gt;&gt;</span> classify_issue(issue)</code>
                <i className="python-cursor" />
              </div>
            </div>}
            {failed && <p>The classifier is unavailable. Try again in a moment.</p>}
            {result && <div className="result">{result.label
              ? <>
                  <strong>{result.label}</strong>
                  <span>Model score {Math.round(result.score * 100)}%</span>
                  <div className="score-track" aria-hidden="true">
                    <div className="score-fill" style={{ '--model-score': result.score }} />
                  </div>
                </>
              : <strong>Add more detail for a clearer suggestion.</strong>}</div>}
          </div>
        </form>
      </div>
    </section>
  )
}

function ScrollGuide({ active, marker }) {
  return (
    <div className="scroll-guide">
      <div className="scroll-ruler" aria-hidden="true">
        <div className="scroll-ticks" />
        <div className="scroll-marker" ref={marker}><span>000%</span></div>
      </div>
      <nav className="chapter-guide" aria-label="Portfolio chapters">
        {chapters.map(({ id, label }) => (
          <a key={id} href={`#${id}`} aria-current={active === id ? 'location' : undefined}>{label}</a>
        ))}
      </nav>
    </div>
  )
}

function App() {
  const [motionPaused, setMotionPaused] = useState(false)
  const [activeChapter, setActiveChapter] = useState('home')
  const scrollMarker = useRef(null)
  useEffect(() => {
    if (!('IntersectionObserver' in window)) return
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue
        entry.target.classList.add('revealed')
        observer.unobserve(entry.target)
      }
    }, { threshold: 0.2 })
    document.querySelectorAll('.reveal').forEach((element) => observer.observe(element))
    return () => observer.disconnect()
  }, [])

  useEffect(() => {
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)')
    const scenes = [...document.querySelectorAll('.scroll-scene')]
    const sections = chapters.map(({ id }) => document.getElementById(id))
    const marker = scrollMarker.current
    let lastChapter = ''
    let lastPercent = -1
    let scheduled = 0

    function draw() {
      scheduled = 0
      const viewport = window.innerHeight
      const root = document.documentElement
      const distance = Math.max(1, root.scrollHeight - viewport)
      const progress = Math.max(0, Math.min(1, window.scrollY / distance))
      const percent = Math.round(progress * 100)
      const chapter = (progress >= 0.998
        ? sections.at(-1)
        : sections.findLast((section) => section.getBoundingClientRect().top <= viewport * 0.38)
      )?.id || chapters[0].id

      if (chapter !== lastChapter) {
        setActiveChapter(chapter)
        lastChapter = chapter
      }
      marker.style.setProperty('--scroll-progress', progress)
      if (percent !== lastPercent) {
        marker.firstElementChild.textContent = `${String(percent).padStart(3, '0')}%`
        lastPercent = percent
      }

      if (motionPaused || preference.matches) {
        scenes.forEach((scene) => scene.style.removeProperty('--scroll-shift'))
        return
      }
      for (const scene of scenes) {
        const { top, bottom } = scene.getBoundingClientRect()
        if (bottom < 0 || top > viewport) continue
        const distance = Math.max(-100, Math.min(150, -top * 0.19))
        scene.style.setProperty('--scroll-shift', `${distance}px`)
      }
    }

    function schedule() {
      if (!scheduled) scheduled = requestAnimationFrame(draw)
    }

    const layout = new ResizeObserver(schedule)
    layout.observe(document.body)
    schedule()
    window.addEventListener('scroll', schedule, { passive: true })
    window.addEventListener('resize', schedule)
    preference.addEventListener('change', schedule)
    return () => {
      cancelAnimationFrame(scheduled)
      layout.disconnect()
      window.removeEventListener('scroll', schedule)
      window.removeEventListener('resize', schedule)
      preference.removeEventListener('change', schedule)
      scenes.forEach((scene) => scene.style.removeProperty('--scroll-shift'))
    }
  }, [motionPaused])

  return (
    <div className={motionPaused ? 'site motion-paused' : 'site'}>
      <a href="#main" className="skip">Skip to content</a>
      <header className="masthead frame">
        <a className="wordmark" href="#home">NM<span>.</span></a>
        <nav aria-label="Main navigation"><a href="#work">Projects</a><a href="#lab">ML lab</a><a href={github}>GitHub <span aria-hidden="true">↗</span></a></nav>
        <button className="motion-button" type="button" aria-pressed={motionPaused} onClick={() => setMotionPaused(!motionPaused)}>Pause motion</button>
      </header>
      <main id="main"><Hero /><Projects /><Classifier /></main>
      <ScrollGuide active={activeChapter} marker={scrollMarker} />
      <footer className="frame footer" id="connect">
        <span>Narayan Mohanta</span>
        <nav className="contact-links" aria-label="Social profiles">
          <a className="text-link" href={github}>GitHub <span aria-hidden="true">↗</span></a>
          <a className="text-link" href={linkedin}>LinkedIn <span aria-hidden="true">↗</span></a>
        </nav>
        <a className="text-link" href="#home">Back to top ↑</a>
      </footer>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)
