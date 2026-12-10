let entries = []
let nextId = 1
const listeners = new Set()

function emit() {
  listeners.forEach((listener) => listener())
}

export function addEntry(entry) {
  const id = nextId++
  entries = [...entries, { id, time: new Date(), ...entry }]
  emit()
  return id
}

export function updateEntry(id, patch) {
  entries = entries.map((entry) => (entry.id === id ? { ...entry, ...patch } : entry))
  emit()
}

export function clearEntries() {
  entries = []
  emit()
}

export function getEntries() {
  return entries
}

export function subscribe(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}
