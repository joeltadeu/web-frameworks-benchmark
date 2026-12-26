(ns book.model
  (:require [clojure.string :as str]
            [next.jdbc.date-time :as date-time]
            [next.jdbc.result-set :as rs]))

;; publication_date becomes a java.time.LocalDate
(date-time/read-as-local)

(defn- camel-case [column]
  (str/replace column #"_(\w)" (comp str/upper-case second)))

(def columns ["id" "title" "isbn" "language_id" "num_pages" "publication_date" "publisher_id"])

(def ^:private labels (zipmap columns (map camel-case columns)))

(defn book-builder
  "A book is a map with the keys :id :title :isbn :languageId :numPages :publicationDate :publisherId."
  [result-set options]
  (rs/as-unqualified-modified-maps result-set (assoc options :label-fn labels)))
