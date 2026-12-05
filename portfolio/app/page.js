import Lanyard from "../components/Lanyard";
import ScrollEffects from "../components/ScrollEffects";
import CopyEmail from "../components/CopyEmail";
import Spotlight from "../components/Spotlight";
import { profile, projects, skills, services, journey } from "./data";

export default function Home() {
  return (
    <>
      <ScrollEffects />
      <div className="top-fade" aria-hidden="true" />

      <main id="top">
        <header className="hero">
          <div className="blob one" aria-hidden="true" />
          <div className="blob two" aria-hidden="true" />
          <h1 className="sr-only">{profile.name}, {profile.role}</h1>
          <Lanyard name={profile.name} role={profile.role} photo={profile.photo} />
        </header>

        <div className="marquee" aria-hidden="true">
          <div>{[...skills, ...skills, ...skills].join("  ✦  ")}</div>
        </div>

        <section id="about" className="block">
          <h2 className="reveal">About me</h2>
          <p className="reveal big">{profile.about}</p>
        </section>

        <section className="block">
          <h2 className="reveal">What I do</h2>
          <div className="services">
            {services.map((s, i) => (
              <div key={s.title} className="reveal" style={{ transitionDelay: `${i * 100}ms` }}>
                <Spotlight>
                  <h3>{s.title}</h3>
                  <p>{s.text}</p>
                  <small>{s.tools}</small>
                </Spotlight>
              </div>
            ))}
          </div>
        </section>

        <section id="work" className="horizontal">
          <div className="sticky">
            <h2>Selected work</h2>
            <div className="track">
              {projects.map((p, i) => (
                <article key={p.title} className="card" style={{ background: p.color }}>
                  <span>0{i + 1}</span>
                  <div>
                    <h3>{p.title}</h3>
                    <p>{p.text}</p>
                    <small>{p.tags}</small>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="block">
          <h2 className="reveal">Skills</h2>
          <ul className="skills">
            {skills.map((s, i) => (
              <li key={s} className="reveal" style={{ transitionDelay: `${i * 70}ms` }}>{s}</li>
            ))}
          </ul>
        </section>

        <section className="block">
          <h2 className="reveal">My journey</h2>
          <ol className="timeline">
            {journey.map((j) => (
              <li key={j.title} className="reveal">
                <small>{j.year}</small>
                <h3>{j.title}</h3>
                <p>{j.text}</p>
              </li>
            ))}
          </ol>
        </section>

        <section id="contact" className="block contact">
          <h2 className="reveal">Let&apos;s work together</h2>
          <a className="reveal button" href={`mailto:${profile.email}`}>{profile.email}</a>
          <CopyEmail email={profile.email} />
          <p className="reveal">
            {profile.links.map((l) => (
              <a key={l.label} href={l.url} target="_blank" rel="noreferrer">{l.label}</a>
            ))}
          </p>
        </section>
      </main>

      <footer>© {new Date().getFullYear()} {profile.name} · {profile.role}</footer>
      <button type="button" className="to-top" aria-label="Back to top">↑</button>
    </>
  );
}
