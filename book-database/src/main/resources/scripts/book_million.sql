-- Grows the 11,127 seed books to exactly 1,000,000 rows with contiguous ids (1..1000000).
USE `performance-books`;

INSERT INTO `book` (id, title, isbn, language_id, num_pages, publication_date, publisher_id)
WITH RECURSIVE copies (n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM copies WHERE n < 89)
SELECT n * 11127 + b.id, b.title, b.isbn, b.language_id, b.num_pages, b.publication_date, b.publisher_id
FROM copies CROSS JOIN `book` b
WHERE n * 11127 + b.id <= 1000000;

ANALYZE TABLE `book`;
