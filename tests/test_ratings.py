from src import ratings


def test_average_per_method(monkeypatch, tmp_path):
    monkeypatch.setattr(ratings, "RATINGS_FILE", tmp_path / "avis.csv")
    assert ratings.average_ratings() == []

    ratings.save_rating("été.pdf", "Lead", 3, {"fidélité": 5, "couverture": 1, "lisibilité": 4})
    ratings.save_rating("été.pdf", "Lead", 5, {"fidélité": 4, "couverture": 2, "lisibilité": 4})
    ratings.save_rating("été.pdf", "BARThez", 3, {"fidélité": 2, "couverture": 3, "lisibilité": 5})

    assert ratings.average_ratings() == [
        {"méthode": "BARThez", "nombre d'avis": 1, "fidélité": "2.0", "couverture": "3.0", "lisibilité": "5.0"},
        {"méthode": "Lead", "nombre d'avis": 2, "fidélité": "4.5", "couverture": "1.5", "lisibilité": "4.0"},
    ]
