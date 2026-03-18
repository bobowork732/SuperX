cmake_minimum_required(VERSION 3.21)

project(SuperX
    VERSION 0.1.0
    DESCRIPTION "SuperX scene editor and renderer scaffold"
    LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(SUPERX_BUILD_WARNINGS "Enable common compiler warnings" ON)
option(SUPERX_ENABLE_SANITIZERS "Enable sanitizers for local development" OFF)
option(SUPERX_ENABLE_WINDOWING "Enable windowing/input integration hooks" ON)
option(SUPERX_ENABLE_GRAPHICS_BACKEND "Enable realtime viewport and GPU compute backend hooks" ON)
option(SUPERX_ENABLE_IMAGE_IO "Enable image import/export integration hooks" ON)
option(SUPERX_ENABLE_DENOISER "Enable denoiser integration hooks" OFF)
option(SUPERX_ENABLE_MODEL_IMPORT_OBJ "Enable OBJ import integration hooks" ON)
option(SUPERX_ENABLE_MODEL_IMPORT_FBX "Enable FBX import integration hooks" OFF)
option(SUPERX_ENABLE_MODEL_IMPORT_GLTF "Enable glTF import integration hooks" ON)
option(SUPERX_ENABLE_AUDIO "Enable audio decode/playback integration hooks" OFF)
option(SUPERX_ENABLE_VIDEO_EXPORT "Enable video encoding/export integration hooks" OFF)

set(SUPERX_WINDOWING_PROVIDER "SDL3" CACHE STRING "Windowing/input provider (e.g. SDL3, GLFW)")
set(SUPERX_GRAPHICS_PROVIDER "Vulkan" CACHE STRING "Graphics backend for viewport and GPU compute (e.g. Vulkan, D3D12, Metal)")
set(SUPERX_IMAGE_IO_PROVIDER "OpenImageIO" CACHE STRING "Image I/O provider")
set(SUPERX_DENOISER_PROVIDER "OpenImageDenoise" CACHE STRING "Denoiser provider")
set(SUPERX_MODEL_IMPORT_PROVIDER "Assimp" CACHE STRING "Primary geometry import provider")
set(SUPERX_AUDIO_PROVIDER "miniaudio" CACHE STRING "Audio decode/playback provider")
set(SUPERX_VIDEO_EXPORT_PROVIDER "FFmpeg" CACHE STRING "Video encoding/export provider")

add_library(superx_integration_config INTERFACE)
add_library(SuperX::IntegrationConfig ALIAS superx_integration_config)

target_include_directories(superx_integration_config
    INTERFACE
        ${CMAKE_CURRENT_SOURCE_DIR}/include)

target_compile_definitions(superx_integration_config
    INTERFACE
        SUPERX_WINDOWING_ENABLED=$<BOOL:${SUPERX_ENABLE_WINDOWING}>
        SUPERX_GRAPHICS_BACKEND_ENABLED=$<BOOL:${SUPERX_ENABLE_GRAPHICS_BACKEND}>
        SUPERX_IMAGE_IO_ENABLED=$<BOOL:${SUPERX_ENABLE_IMAGE_IO}>
        SUPERX_DENOISER_ENABLED=$<BOOL:${SUPERX_ENABLE_DENOISER}>
        SUPERX_IMPORT_OBJ_ENABLED=$<BOOL:${SUPERX_ENABLE_MODEL_IMPORT_OBJ}>
        SUPERX_IMPORT_FBX_ENABLED=$<BOOL:${SUPERX_ENABLE_MODEL_IMPORT_FBX}>
        SUPERX_IMPORT_GLTF_ENABLED=$<BOOL:${SUPERX_ENABLE_MODEL_IMPORT_GLTF}>
        SUPERX_AUDIO_ENABLED=$<BOOL:${SUPERX_ENABLE_AUDIO}>
        SUPERX_VIDEO_EXPORT_ENABLED=$<BOOL:${SUPERX_ENABLE_VIDEO_EXPORT}>
        SUPERX_WINDOWING_PROVIDER="${SUPERX_WINDOWING_PROVIDER}"
        SUPERX_GRAPHICS_PROVIDER="${SUPERX_GRAPHICS_PROVIDER}"
        SUPERX_IMAGE_IO_PROVIDER="${SUPERX_IMAGE_IO_PROVIDER}"
        SUPERX_DENOISER_PROVIDER="${SUPERX_DENOISER_PROVIDER}"
        SUPERX_MODEL_IMPORT_PROVIDER="${SUPERX_MODEL_IMPORT_PROVIDER}"
        SUPERX_AUDIO_PROVIDER="${SUPERX_AUDIO_PROVIDER}"
        SUPERX_VIDEO_EXPORT_PROVIDER="${SUPERX_VIDEO_EXPORT_PROVIDER}")

set_property(TARGET superx_integration_config PROPERTY EXPORT_NAME IntegrationConfig)

add_library(superx_core
    src/renderer/render_scene.cpp
    src/renderer/realtime_renderer.cpp
    src/renderer/path_tracer.cpp
    src/renderer/renderer_system.cpp
    src/scene/scene.cpp
    src/io/project_io.cpp
    src/io/supxr_document.cpp
    src/io/import/obj_importer.cpp
    src/io/import/fbx_importer.cpp
    src/io/import/gltf_importer.cpp
    src/io/export/frame_exporter.cpp
    src/io/export/video_exporter.cpp
    src/editor/editor_app.cpp
    src/animation/timeline.cpp
    src/media/export_pipeline.cpp)

add_library(SuperX::Core ALIAS superx_core)

target_include_directories(superx_core
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/include)

target_compile_features(superx_core PUBLIC cxx_std_20)
target_link_libraries(superx_core PUBLIC SuperX::IntegrationConfig)

if(SUPERX_BUILD_WARNINGS)
    if(MSVC)
        target_compile_options(superx_core PRIVATE /W4 /permissive-)
    else()
        target_compile_options(superx_core PRIVATE -Wall -Wextra -Wpedantic)
    endif()
endif()

if(SUPERX_ENABLE_SANITIZERS AND NOT MSVC)
    target_compile_options(superx_core PRIVATE -fsanitize=address,undefined)
    target_link_options(superx_core PRIVATE -fsanitize=address,undefined)
endif()

add_executable(superx_app src/main.cpp)
add_executable(SuperX::App ALIAS superx_app)
target_link_libraries(superx_app PRIVATE superx_core)

set_target_properties(superx_app PROPERTIES OUTPUT_NAME superx)

install(TARGETS superx_app superx_core superx_integration_config)
