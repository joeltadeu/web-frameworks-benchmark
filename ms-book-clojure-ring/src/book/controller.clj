(ns book.controller
  (:require [book.service :as service]
            [jsonista.core :as json]
            [reitit.ring :as ring]
            [ring.core.protocols :refer [StreamableResponseBody]]
            [ring.middleware.params :refer [wrap-params]])
  (:import (java.io BufferedOutputStream OutputStream)))

(defn- json-response [status body]
  {:status status :headers {"Content-Type" "application/json"} :body body})

(defn- find-by-id [db {{:keys [id]} :path-params}]
  (if-let [book (some->> (parse-long id) (service/find-by-id db))]
    (json-response 200 (json/write-value-as-bytes book))
    (json-response 404 "{\"error\":\"Book not found\"}")))

(defn- all-books [db]
  (reify StreamableResponseBody
    (write-body-to-stream [_ _ output]
      (with-open [out (BufferedOutputStream. output 65536)]
        (let [separator (volatile! (int \[))]
          (service/run-all! db (fn [book]
                                 (.write ^OutputStream out (int @separator))
                                 (vreset! separator (int \,))
                                 (.write ^OutputStream out ^bytes (json/write-value-as-bytes book))))
          (when (= (int \[) @separator)
            (.write out (int \[)))
          (.write out (int \])))))))

(defn- find-books [db {{:strs [after limit] :or {after "0"}} :query-params}]
  (if (nil? limit)
    (json-response 200 (all-books db))
    (let [after (parse-long after) limit (parse-long limit)]
      (if (and after limit)
        (json-response 200 (json/write-value-as-bytes (service/find-page db after limit)))
        (json-response 400 "{\"error\":\"after and limit must be numbers\"}")))))

(defn handler [db]
  (ring/ring-handler
   (ring/router
    ["/v1/books"
     ["" {:get {:handler (wrap-params #(find-books db %))}}]
     ["/:id" {:get {:handler #(find-by-id db %)}}]])
   (ring/create-default-handler)))
