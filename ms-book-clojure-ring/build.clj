(ns build
  (:require [clojure.tools.build.api :as b]))

(defn uber [_]
  (let [basis (b/create-basis)]
    (b/compile-clj {:basis basis
                    :src-dirs ["src"]
                    :class-dir "target/classes"
                    :compile-opts {:direct-linking true}})
    (b/uber {:basis basis
             :class-dir "target/classes"
             :uber-file "target/app.jar"
             :main 'book.main})))
