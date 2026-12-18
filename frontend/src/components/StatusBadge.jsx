const COLORS = {
  new: 'secondary',
  confirmed: 'info',
  in_progress: 'info',
  shipped: 'primary',
  delivered: 'success',
  completed: 'success',
  cancelled: 'danger',
}

function StatusBadge({ status, label }) {
  return <span className={`badge text-bg-${COLORS[status] ?? 'secondary'}`}>{label}</span>
}

export default StatusBadge
