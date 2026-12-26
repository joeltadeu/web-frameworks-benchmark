(ns book.repository
  (:require [book.model :as model]
            [clojure.string :as str]
            [next.jdbc :as jdbc]
            [next.jdbc.connection :as connection]
            [next.jdbc.result-set :as rs])
  (:import (com.zaxxer.hikari HikariDataSource)))

(def ^:private select (str "SELECT " (str/join ", " model/columns) " FROM book"))
(def ^:private by-id (str select " WHERE id = ?"))
(def ^:private page (str select " WHERE id > ? ORDER BY id LIMIT ?"))
(def ^:private options {:builder-fn model/book-builder})

(defn data-source []
  (connection/->pool HikariDataSource
                     {:jdbcUrl (str "jdbc:mysql://book-mysql-db:3306/performance-books?sslMode=DISABLED"
                                    "&allowPublicKeyRetrieval=true&useServerPrepStmts=true&cachePrepStmts=true"
                                    "&cacheServerConfiguration=true&useLocalSessionState=true"
                                    "&elideSetAutoCommits=true&maintainTimeStats=false")
                      :username "root"
                      :password "root"
                      :maximumPoolSize 32}))

(defn find-by-id [db id]
  (jdbc/execute-one! db [by-id id] options))

(defn find-page [db after limit]
  (jdbc/execute! db [page after limit] options))

(defn run-all!
  "Calls f with each book, so the table is never held in memory."
  [db f]
  (run! #(f (rs/datafiable-row % db options))
        ;; Integer/MIN_VALUE is how Connector/J is told to stream rows instead of buffering them all
        (jdbc/plan db [select] (assoc options :fetch-size Integer/MIN_VALUE
                                      :result-type :forward-only
                                      :concurrency :read-only))))
