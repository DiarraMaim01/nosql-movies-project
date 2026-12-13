// ======================================
// INITIALISATION ET VERIFICATION NEO4J
// Projet : NoSQL Movies API
// ======================================

// 1. Vérifier les films
MATCH (m:Movie)
RETURN count(m) AS total_movies;

// 2. Vérifier les personnes
MATCH (p:Person)
RETURN count(p) AS total_persons;

// 3. Vérifier les relations REVIEWED
MATCH (p:Person)-[r:REVIEWED]->(m:Movie)
RETURN count(r) AS total_reviews;

// 4. Afficher quelques films
MATCH (m:Movie)
RETURN m.title, m.released
LIMIT 5;

// 5. Afficher quelques avis
MATCH (p:Person)-[r:REVIEWED]->(m:Movie)
RETURN
    p.name AS user,
    m.title AS movie,
    m.released AS released,
    r.rating AS rating,
    r.summary AS summary
LIMIT 10;

// 6. Vérifier les relations du graphe
MATCH (p:Person)-[r:REVIEWED]->(m:Movie)
RETURN DISTINCT type(r) AS relationship_type;
