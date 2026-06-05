cmake_minimum_required(VERSION 3.24)
project(SuperX VERSION 0.2.0 LANGUAGES C CXX)

option(SUPERX_ENABLE_CUDA "Build the SuperX CUDA backend" OFF)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(superx_native SHARED
    native/src/superx_c_api.cc
    native/src/superx_context.cc
    native/src/superx_scene.cc
    native/src/superx_cpu_renderer.cc
    native/src/superx_bvh.cc
    native/shaders/superx_bsdf.cc
    native/shaders/superx_lights.cc
)

target_include_directories(superx_native
    PUBLIC
        native/src
        native/shaders
)

target_compile_definitions(superx_native PRIVATE SUPERX_VERSION=\"0.2.0\")

if(WIN32)
    target_compile_definitions(superx_native PRIVATE SUPERX_BUILD_DLL=1 NOMINMAX=1)
endif()

if(SUPERX_ENABLE_CUDA)
    enable_language(CUDA)
    target_sources(superx_native PRIVATE native/cuda/superx_cuda.cu)
    target_compile_definitions(superx_native PRIVATE SUPERX_ENABLE_CUDA=1)
    set_target_properties(superx_native PROPERTIES CUDA_STANDARD 17 CUDA_STANDARD_REQUIRED ON)
endif()

add_executable(superx_native_smoke tests/native_smoke.cc)
target_link_libraries(superx_native_smoke PRIVATE superx_native)
