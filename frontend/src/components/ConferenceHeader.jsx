import { useState } from 'react'

export function ConferenceHeader({ subtitle, children, stackMain = false }) {
  const [logoSrc, setLogoSrc] = useState('/kashmir-logo.png')

  const onLogoError = () => {
    setLogoSrc((prev) =>
      prev === '/kashmir-logo.png' ? '/kashmir-logo.svg' : prev,
    )
  }

  const brand = (
    <div className="conference-hero-body">
      <div className="conference-brand-text">
        <h1 className="conference-title">Kashmir Annual Sales Conference</h1>
        {subtitle ? <p className="conference-subtitle">{subtitle}</p> : null}
      </div>
    </div>
  )

  return (
    <header
      className={
        stackMain ? 'conference-hero conference-hero--stack-main' : 'conference-hero'
      }
    >
      <div className="conference-logo-anchor">
        <div className="conference-logo-wrap">
          <img
            className="conference-logo"
            src={logoSrc}
            alt=""
            decoding="async"
            onError={onLogoError}
          />
        </div>
      </div>
      {stackMain ? (
        <div className="conference-checkin-stack">
          {brand}
          {children}
        </div>
      ) : (
        <>
          {brand}
          {children ? (
            <div className="conference-hero-actions">{children}</div>
          ) : null}
        </>
      )}
    </header>
  )
}
