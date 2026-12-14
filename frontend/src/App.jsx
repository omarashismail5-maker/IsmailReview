
import { useState } from 'react'

function App() {
  const [mode, setMode] = useState('writing')
  const [draft, setDraft] = useState('')
  const [file, setFile] = useState(null)
  const [resumeResult, setResumeResult] = useState(null)
  const [resumeImprovedText, setResumeImprovedText] = useState('')
  const [resumeCopyMessage, setResumeCopyMessage] = useState('')
  const [resumeError, setResumeError] = useState('')
  const [resumeConsent, setResumeConsent] = useState(false)
  const [isResumeReviewing, setIsResumeReviewing] = useState(false)
  const [reviewResult, setReviewResult] = useState(null)
  const [improvedText, setImprovedText] = useState('')
  const [copyMessage, setCopyMessage] = useState('')
  const [reviewError, setReviewError] = useState('')
  const [isReviewing, setIsReviewing] = useState(false)
  const [isExporting, setIsExporting] = useState(false)
  const [exportError, setExportError] = useState('')

  async function handleWritingReview() {
    if (!draft.trim()) return

    setIsReviewing(true)
    setReviewError('')
    setReviewResult(null)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/review/writing',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ draft })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Review failed.')
      }

      setReviewResult(data)
      setImprovedText(data.review.improved_version)
      setCopyMessage('')

    } catch (error) {
      setExportError(
        error instanceof TypeError
          ? 'Unable to connect to the server. Please try again later.'
          : error.message
      )
    } finally {
      setIsReviewing(false)
    }
  }

  async function handleResumeReview() {
    if (!file || !resumeConsent || isResumeReviewing) return

    setIsResumeReviewing(true)
    setResumeError('')
    setResumeResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('consent', 'true')

      const response = await fetch(
        'http://127.0.0.1:8000/review/resume',
        {
          method: 'POST',
          body: formData
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Resume review failed.')
      }

      setResumeResult(data)
      setResumeImprovedText(data.review.improved_version)
      setResumeCopyMessage('')

    } catch (error) {
      setResumeError(error.message)
    } finally {
      setIsResumeReviewing(false)
    }
  }

  async function handlePDFExport(review) {
    if (!review || isExporting) return

    setIsExporting(true)
    setExportError('')

    try {
      // Request a PDF from our backend.
      const response = await fetch(
        'http://127.0.0.1:8000/export/pdf',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ review })
        }
      )

      if (!response.ok) {
        throw new Error('Unable to generate PDF.')
      }

      // Convert the response into a downloadable file.
      const pdfBlob = await response.blob()

      // Create a temporary URL for the PDF.
      const url = URL.createObjectURL(pdfBlob)

      // Trigger the browser download.
      const link = document.createElement('a')
      link.href = url
      link.download = 'IsmailReview_Feedback.pdf'

      document.body.appendChild(link)
      link.click()
      link.remove()

      // Release the temporary URL after download initiation.
      setTimeout(() => URL.revokeObjectURL(url), 1000)

    } catch (error) {
      setExportError(error.message)
    } finally {
      setIsExporting(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#14171B] text-[#F0F1F3]">

      {/* Navigation */}
      <header className="border-b border-[#30343B]">
        <div className="mx-auto flex max-w-5xl items-center px-6 py-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#303640] font-semibold">
            IR
          </div>
          <div className="ml-3">
            <h1 className="text-xl font-semibold">IsmailReview</h1>
            <p className="text-xs text-gray-400">AI Writing Assistant</p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-3xl px-6 py-14">

        <div className="mb-10">
          <h2 className="text-4xl font-semibold tracking-tight">
            Make every word count.
          </h2>
          <p className="mt-3 text-gray-400">
            Get personalized AI feedback to strengthen your
            resumes, essays, and application writing.
          </p>
        </div>

        {/* Review Mode Selection */}
        <div className="mb-6 flex gap-2 rounded-xl bg-[#22262C] p-1">
          <button
            onClick={() => {
              setMode('writing')
              setExportError('')
            }}
            className={`flex-1 rounded-lg px-4 py-3 text-sm font-medium transition ${
              mode === 'writing'
                ? 'bg-[#3B424C] text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            Writing Review
          </button>

          <button
            onClick={() => {
              setMode('resume')
              setExportError('')
            }}
            className={`flex-1 rounded-lg px-4 py-3 text-sm font-medium transition ${
              mode === 'resume'
                ? 'bg-[#3B424C] text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            Full Resume Review
          </button>
        </div>

        {/* Review Workspace */}
        <section className="rounded-2xl border border-[#343941] bg-[#22262C] p-6">

          {mode === 'writing' ? (
            <>
              <h3 className="mb-2 text-lg font-semibold">Your Writing</h3>
              <p className="mb-5 text-sm text-gray-400">
                Paste your draft below to get started.
              </p>

              <textarea
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                placeholder="Start writing or paste your draft here..."
                className="h-56 w-full resize-y rounded-xl border border-[#3B424C] bg-[#191C21] p-4 text-sm text-white outline-none focus:border-[#8996A8]"
              />

              <p className="mt-2 text-right text-xs text-gray-500">
                {draft.trim() ? draft.trim().split(/\s+/).length : 0} words
              </p>
            </>
          ) : (
            <>
              <h3 className="mb-2 text-lg font-semibold">Upload Your Resume</h3>
              <p className="mb-5 text-sm text-gray-400">
                Upload a PDF or Word document for a complete review.
              </p>

              <label className="flex min-h-44 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-[#49515D] bg-[#191C21] p-6 text-center hover:border-[#8996A8]">
                <span className="font-medium">
                  {file ? file.name : 'Choose a resume'}
                </span>
                <span className="mt-2 text-sm text-gray-400">
                  PDF or DOCX
                </span>
                <input
                  type="file"
                  accept=".pdf,.docx"
                  className="hidden"
                  onChange={(e) => {
                    setFile(e.target.files?.[0] ?? null)
                    setResumeConsent(false)
                    setResumeResult(null)
                    setResumeError('')
                  }}
                />
              </label>
              <label className="mt-5 flex items-start gap-3 text-sm text-gray-300">
                <input
                  type="checkbox"
                  checked={resumeConsent}
                  onChange={(e) => setResumeConsent(e.target.checked)}
                  className="mt-1 accent-[#AAB4BF]"
                />

                <span>
                  I understand that my resume's text will be sent
                  to OpenAI for AI-powered analysis.
                </span>
              </label>
            </>
          )}

          <div className="mt-6 flex items-center justify-between gap-4">
            <span className="text-xs text-gray-500">
              AI-generated feedback may contain inaccuracies.
            </span>
            <button
              onClick={
                mode === 'writing'
                  ? handleWritingReview
                  : handleResumeReview
              }
              disabled={
                mode === 'writing'
                  ? !draft.trim() || isReviewing
                  : !file || !resumeConsent || isResumeReviewing
              }
              className="rounded-lg bg-[#AAB4BF] px-6 py-3 text-sm font-semibold text-[#14171B] hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
            >
              {isReviewing || isResumeReviewing
                ? 'Analyzing...'
                : `Analyze ${mode === 'writing' ? 'Writing' : 'Resume'}`}
            </button>
          </div>
        </section>
        {mode === 'writing' && reviewError && (
          <p role="alert" className="mt-6 text-red-400">
            {reviewError}
          </p>
        )}

        {mode === 'writing' && reviewResult && (
          <section className="mt-6 rounded-2xl border border-[#343941] bg-[#22262C] p-6">
            <div className="mb-4 flex items-center justify-between gap-3">

              <h3 className="text-xl font-semibold">
                Your AI Review
              </h3>

              <button
                type="button"
                onClick={() => handlePDFExport({
                  ...reviewResult.review,
                  improved_version: improvedText
                })}
                disabled={isExporting}
                className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isExporting ? 'Exporting...' : 'Download PDF'}
              </button>

            </div>
            <div className="space-y-6">

              {/* Writing Type and Score */}
              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-xl bg-[#191C21] p-4">
                  <p className="text-sm text-gray-400">Writing Type</p>
                  <p className="mt-2 font-semibold">
                    {reviewResult.input_type}
                  </p>
                </div>

                <div className="rounded-xl bg-[#191C21] p-4">
                  <p className="text-sm text-gray-400">Overall Score</p>
                  <p className="mt-2 text-2xl font-semibold">
                    {reviewResult.review.score}/10
                  </p>
                </div>
              </div>

              {/* Overall Impression */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Overall Impression
                </h4>
                <p className="leading-7 text-gray-300">
                  {reviewResult.review.overall_impression}
                </p>
              </div>

              {/* Strengths */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Strengths
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {reviewResult.review.strengths.map((strength, index) => (
                    <li key={index}>{strength}</li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Areas for Improvement
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {reviewResult.review.weaknesses.map((weakness, index) => (
                    <li key={index}>{weakness}</li>
                  ))}
                </ul>
              </div>

              {/* Why It Matters */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Why It Matters
                </h4>
                <p className="leading-7 text-gray-300">
                  {reviewResult.review.why_it_matters}
                </p>
              </div>

              {/* Suggested Improvements */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Suggested Improvements
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {reviewResult.review.suggested_improvements.map(
                    (improvement, index) => (
                      <li key={index}>{improvement}</li>
                    )
                  )}
                </ul>
              </div>
     
              {/* Improved Version */}
              <div className="rounded-xl border border-[#49515D] bg-[#191C21] p-5">

                <h4 className="mb-2 text-lg font-semibold">
                  Improved Version
                </h4>

                <p className="mb-4 text-sm text-gray-400">
                  Edit the AI-generated suggestion or copy it.
                </p>

                <textarea
                  value={improvedText}
                  onChange={(e) => {
                    setImprovedText(e.target.value)
                    setCopyMessage('')
                  }}
                  className="min-h-36 w-full resize-y rounded-xl border border-[#3B424C] bg-[#14171B] p-4 text-sm leading-7 text-gray-200 outline-none focus:border-[#8996A8]"
                />

                <div className="mt-4 flex items-center justify-between gap-3">

                  <span className="text-xs text-gray-400" role="status">
                    {copyMessage}
                  </span>

                  <button
                    type="button"
                    disabled={!improvedText}
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(improvedText)
                        setCopyMessage('Copied to clipboard!')
                      } catch {
                        setCopyMessage('Unable to copy. Please select the text manually.')
                      }
                    }}
                    className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    Copy Text
                  </button>

                </div>

              </div>

            </div>

          </section>
        )}
        {/* Full Resume Review Results */}
        
        {/* Display the complete resume analysis */}
        {mode === 'resume' && resumeResult && (
          <section className="mt-6 rounded-2xl border border-[#343941] bg-[#22262C] p-6">
            <div className="flex items-center justify-between gap-3">

              <h3 className="text-xl font-semibold">
                Your Resume Review
              </h3>

              <button
                type="button"
                onClick={() => handlePDFExport({
                  ...resumeResult.review,
                  improved_version: resumeImprovedText
                })}
                disabled={isExporting}
                className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isExporting ? 'Exporting...' : 'Download PDF'}
              </button>

            </div>
            <p className="mt-2 text-sm text-gray-400">
              Analyzed: {resumeResult.filename}
            </p>

            <div className="mt-6 space-y-6">

              {/* Overall Score */}
              <div className="rounded-xl bg-[#191C21] p-4">
                <p className="text-sm text-gray-400">
                  Overall Resume Score
                </p>
                <p className="mt-2 text-3xl font-semibold">
                  {resumeResult.review.score}/10
                </p>
              </div>

              {/* Overall Impression */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Overall Impression
                </h4>
                <p className="leading-7 text-gray-300">
                  {resumeResult.review.overall_impression}
                </p>
              </div>

              {/* Strengths */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Strengths
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {resumeResult.review.strengths.map((strength, index) => (
                    <li key={index}>{strength}</li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Areas for Improvement
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {resumeResult.review.weaknesses.map((weakness, index) => (
                    <li key={index}>{weakness}</li>
                  ))}
                </ul>
              </div>

              {/* Why It Matters */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Why It Matters
                </h4>
                <p className="leading-7 text-gray-300">
                  {resumeResult.review.why_it_matters}
                </p>
              </div>

              {/* Suggested Improvements */}
              <div>
                <h4 className="mb-2 text-lg font-semibold">
                  Suggested Improvements
                </h4>
                <ul className="list-disc space-y-2 pl-5 text-gray-300">
                  {resumeResult.review.suggested_improvements.map(
                    (improvement, index) => (
                      <li key={index}>{improvement}</li>
                    )
                  )}
                </ul>
              </div>

              {/* Example Improved Bullet */}
              <div className="rounded-xl border border-[#49515D] bg-[#191C21] p-5">

                <h4 className="mb-2 text-lg font-semibold">
                  Example Improved Bullet
                </h4>

                <p className="mb-4 text-sm text-gray-400">
                  Edit the AI-generated suggestion or copy it.
                </p>

                <textarea
                  value={resumeImprovedText}
                  onChange={(e) => {
                    setResumeImprovedText(e.target.value)
                    setResumeCopyMessage('')
                  }}
                  className="min-h-36 w-full resize-y rounded-xl border border-[#3B424C] bg-[#14171B] p-4 text-sm leading-7 text-gray-200 outline-none focus:border-[#8996A8]"
                />

                <div className="mt-4 flex items-center justify-between">

                  <span className="text-xs text-gray-400">
                    {resumeCopyMessage}
                  </span>

                  <button
                    type="button"
                    disabled={!resumeImprovedText}
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(resumeImprovedText)
                        setResumeCopyMessage('Copied to clipboard!')
                      } catch {
                        setResumeCopyMessage('Unable to copy.')
                      }
                    }}
                    className="rounded-lg bg-[#AAB4BF] px-5 py-2 text-sm font-semibold text-[#14171B] hover:bg-white disabled:opacity-50"
                  >
                    Copy Text
                  </button>

                </div>

              </div>

            </div>
          </section>
        )}

        {/* Display resume review errors */}
        {mode === 'resume' && resumeError && (
          <div
            role="alert"
            className="mt-6 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400"
          >
            {resumeError}
          </div>
        )}

        {/* Display PDF export errors */}
        {exportError && (
          <p role="alert" className="mt-6 text-red-400">
            {exportError}
          </p>
        )}
      </main>
    </div>
  )
}

export default App