cmake_minimum_required(VERSION 3.20)
project(SuperX VERSION 0.2.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(superx_core
    src/core/renderer.cc
    src/core/integrator.cc
    src/scene/scene_loader.cc
    src/lights/light.cc
    src/io/output.cc
)

target_include_directories(superx_core PUBLIC src src/core src/scene src/lights src/io)

add_executable(superx_cli src/main.cc)
target_link_libraries(superx_cli PRIVATE superx_core)
