import ContentCard from "./ContentCard";

export default function ContentGrid({ items }) {
  if (!items?.length) return null;
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-2 2xl:grid-cols-2">
      {items.map((item) => (
        <ContentCard key={item.id + item.url} item={item} />
      ))}
    </div>
  );
}
