(ns book.service
  (:require [book.repository :as repository]))

(defn find-by-id [db id]
  (repository/find-by-id db id))

(defn find-page [db after limit]
  (repository/find-page db after (-> limit (max 1) (min 1000))))

(defn run-all! [db f]
  (repository/run-all! db f))
