export default function Status({value}: {value: string}) {
  return <span className={`status status-${value}`}><span aria-hidden="true"/>{value.replaceAll('_', ' ')}</span>;
}
