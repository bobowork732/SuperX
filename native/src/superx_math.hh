#pragma once

#include <algorithm>
#include <cmath>

namespace superx {

struct Vec3 {
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;

    Vec3() = default;
    Vec3(float px, float py, float pz) : x(px), y(py), z(pz) {}

    Vec3 operator+(const Vec3& other) const { return {x + other.x, y + other.y, z + other.z}; }
    Vec3 operator-(const Vec3& other) const { return {x - other.x, y - other.y, z - other.z}; }
    Vec3 operator*(const Vec3& other) const { return {x * other.x, y * other.y, z * other.z}; }
    Vec3 operator*(float value) const { return {x * value, y * value, z * value}; }
    Vec3 operator/(float value) const { return {x / value, y / value, z / value}; }
    Vec3& operator+=(const Vec3& other) {
        x += other.x;
        y += other.y;
        z += other.z;
        return *this;
    }
};

inline Vec3 operator*(float value, const Vec3& v) {
    return v * value;
}

inline float dot(const Vec3& a, const Vec3& b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

inline Vec3 cross(const Vec3& a, const Vec3& b) {
    return {
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x,
    };
}

inline float length(const Vec3& v) {
    return std::sqrt(dot(v, v));
}

inline Vec3 normalize(const Vec3& v) {
    const float len = length(v);
    if (len <= 0.0f) {
        return {};
    }
    return v / len;
}

inline Vec3 clamp(const Vec3& v, float lo = 0.0f, float hi = 1.0f) {
    return {
        std::min(std::max(v.x, lo), hi),
        std::min(std::max(v.y, lo), hi),
        std::min(std::max(v.z, lo), hi),
    };
}

struct Ray {
    Vec3 origin;
    Vec3 direction;
};

}  // namespace superx
