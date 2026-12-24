// A small app whose empty screens are filled already. The automatic test runs scan, draw and check on it.
import EmptyScene from './components/blankling/EmptyScene'
import ErrorScene from './components/blankling/ErrorScene'
import SearchScene from './components/blankling/SearchScene'

export default function App({ recipes, query, found, error, retry, clear, add }) {
  if (error)
    return (
      <main role="alert">
        <ErrorScene />
        <h2>We could not load your recipes</h2>
        <button onClick={retry}>Try again</button>
      </main>
    )
  if (recipes.length === 0)
    return (
      <main>
        <EmptyScene />
        <h2>No recipes yet</h2>
        <p>The ones you save will be here.</p>
        <button onClick={add}>Add a recipe</button>
      </main>
    )
  if (found.length === 0)
    return (
      <main>
        <SearchScene />
        <h2>Nothing for “{query}”</h2>
        <button onClick={clear}>Clear search</button>
      </main>
    )
  return <ul>{found.map((r) => <li key={r.id}>{r.name}</li>)}</ul>
}
