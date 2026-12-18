import { useEffect, useRef, useState } from 'react'

// Загружает данные, когда меняется key (строка с параметрами запроса).
// Флаг ignore не даёт устаревшему ответу перезаписать свежий.
export function useLoad(load, key) {
  const [state, setState] = useState({ key: null, data: null, error: null })
  const [attempt, setAttempt] = useState(0)
  const loadRef = useRef(load)
  useEffect(() => {
    loadRef.current = load
  })

  useEffect(() => {
    let ignore = false
    loadRef.current()
      .then((data) => !ignore && setState({ key, data, error: null }))
      .catch((error) => !ignore && setState({ key, data: null, error }))
    return () => {
      ignore = true
    }
  }, [key, attempt])

  const ready = state.key === key
  return {
    loading: !ready,
    data: ready ? state.data : null,
    error: ready ? state.error : null,
    reload: () => {
      setState((prev) => ({ ...prev, key: null }))
      setAttempt((prev) => prev + 1)
    },
    setData: (update) => setState((prev) => ({ ...prev, data: update(prev.data) })),
  }
}
