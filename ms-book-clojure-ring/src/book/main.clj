(ns book.main
  (:require [book.controller :as controller]
            [book.repository :as repository]
            [ring.adapter.jetty :as jetty])
  (:gen-class))

(defn -main [& _]
  (jetty/run-jetty (controller/handler (repository/data-source))
                   {:port 8080 :send-server-version? false}))
