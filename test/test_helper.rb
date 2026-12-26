$LOAD_PATH.unshift File.expand_path("../lib", __dir__)
require "passive_model"

require "minitest/autorun"

if ENV["CI_JUNIT_DIR"]
  require "minitest/reporters"
  Minitest::Reporters.use! [
    Minitest::Reporters::DefaultReporter.new,
    Minitest::Reporters::JUnitReporter.new(ENV.fetch("CI_JUNIT_DIR"))
  ]
end
