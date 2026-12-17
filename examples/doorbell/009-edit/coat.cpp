// 3D coat, hood, hands, props and floor contact for fixed door cameras.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
constexpr double PI = 3.14159265359;
struct V {
  double x, y, z;
  V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  V operator-(V a) const { return {x - a.x, y - a.y, z - a.z}; }
  V operator*(double k) const { return {x * k, y * k, z * k}; }
  double dot(V a) const { return x * a.x + y * a.y + z * a.z; }
  V cross(V a) const {
    return {y * a.z - z * a.y, z * a.x - x * a.z, x * a.y - y * a.x};
  }
  V unit() const { return *this * (1 / sqrt(dot(*this) + 1e-12)); }
};
struct Point {
  double x, y, z;
  V col;
};
double smooth(double t) {
  t = clamp(t, 0., 1.);
  return t * t * (3 - 2 * t);
}
double sq(double x) { return x * x; }
struct Scene {
  int n;
  unsigned char *buf;
  vector<float> depth;
  double X, Z, C, S;
  V transform(V a) {
    return {X + C * a.x - S * a.z, a.y, Z + S * a.x + C * a.z};
  }
  Point proj(V p, V rgb = {}) {
    double f = max(32., p.z + .205 * p.y), a = p.x * 1.042025 / f,
           b = (p.y - .205 * p.z) / f;
    double k = 1.67, r = a * a + b * b;
    for (int j = 0; j < 6; j++)
      k = .5 * (k + 1.67 * (1 + .64 * r / (k * k)));
    return {n * (.5 + a / k), n * (.5 + b / k), p.z, rgb};
  }
  void tri(Point a, Point b, Point c) {
    int x0 = max(0, int(ceil(min({a.x, b.x, c.x})))),
        x1 = min(n - 1, int(max({a.x, b.x, c.x})));
    int y0 = max(0, int(ceil(min({a.y, b.y, c.y})))),
        y1 = min(n - 1, int(max({a.y, b.y, c.y})));
    if (x1 < x0 || y1 < y0)
      return;
    double u = b.x - a.x, v = b.y - a.y, w = c.x - a.x, h = c.y - a.y,
           det = u * h - v * w;
    if (abs(det) < .00001)
      return;
    for (int y = y0; y <= y1; y++)
      for (int x = x0; x <= x1; x++) {
        double s = ((x - a.x) * h - (y - a.y) * w) / det,
               t = ((y - a.y) * u - (x - a.x) * v) / det, k = 1 - s - t;
        if (min({s, t, k}) < -.00001)
          continue;
        float z = a.z * k + b.z * s + c.z * t;
        int i = y * n + x;
        if (z < 12 || z > depth[i])
          continue;
        depth[i] = z;
        V col = a.col * k + b.col * s + c.col * t;
        buf[3 * i] = clamp(col.x, 0., 255.);
        buf[3 * i + 1] = clamp(col.y, 0., 255.);
        buf[3 * i + 2] = clamp(col.z, 0., 255.);
      }
  }
  template <class F> void mesh(int nx, int ny, V color, double gloss, F func) {
    int pitch = nx + 1;
    vector<V> grid(pitch * (ny + 1));
    vector<Point> pts(grid.size());
    for (int j = 0; j <= ny; j++)
      for (int i = 0; i <= nx; i++)
        grid[j * pitch + i] = transform(func(i * 1. / nx, j * 1. / ny));
    for (int j = 0; j <= ny; j++)
      for (int i = 0; i <= nx; i++) {
        int a = j * pitch + i;
        V p = grid[a], e = (p * -1).unit();
        V norm =
            (grid[a + (i < nx)] - grid[a - (i > 0)])
                .cross(grid[a + (j < ny) * pitch] - grid[a - (j > 0) * pitch])
                .unit();
        if (norm.dot(e) < 0)
          norm = norm * -1;
        V l = (V{-302, -847, 1030} - p).unit(),
          l2 = (V{550, -370, 1520} - p).unit();
        double occ = .37 + .63 * smooth((p.z - 52) / 720),
               d = max(0., norm.dot(l)), d2 = max(0., norm.dot(l2));
        double spec = pow(max(0., norm.dot((l + e).unit())), 34) +
                      .48 * pow(max(0., norm.dot((l2 + e).unit())), 73);
        double rim = pow(1 - norm.dot(e), 3);
        double gain = (.29 + .79 * d + .24 * d2 + .055 * norm.x) * occ;
        V light = color * gain +
                  V{.83, .98, 1.} * ((spec * gloss + rim * .27 * gloss) * occ) +
                  V{3, 5, 7};
        if (gloss < 0)
          light = color;
        pts[a] = proj(p, light);
        if (i && j) {
          tri(pts[a], pts[a - 1], pts[a - pitch]);
          tri(pts[a - pitch - 1], pts[a - 1], pts[a - pitch]);
        }
      }
  }
  void ball(V center, V r, V rgb, double gloss = 15) {
    mesh(20, 14, rgb, gloss, [=](double a, double b) {
      a *= 2 * PI;
      b *= PI;
      return center +
             V{r.x * cos(a) * sin(b), -r.y * cos(b), r.z * sin(a) * sin(b)};
    });
  }
  void rod(V a, V b, double r, V rgb, double gloss = 50) {
    V dir = (b - a).unit(), p = dir.cross({.3, .7, .5}).unit(),
      q = dir.cross(p);
    mesh(10, 6, rgb, gloss, [=](double u, double v) {
      return a + (b - a) * v + p * (cos(2 * PI * u) * r) +
             q * (sin(2 * PI * u) * r);
    });
  }
  void shadow() {
    auto c = proj({X, 977, Z});
    double w = n * .2 * 1000 / (Z + 200), h = w * .23;
    for (int y = max(0, int(c.y - h * 3)); y < min(double(n), c.y + h * 3); y++)
      for (int x = 0; x < n; x++) {
        double r = sq((x - c.x) / w) + sq((y - c.y) / h);
        double s = 1 - .7 * exp(-r) - .18 * exp(-r * .31);
        for (int k = 0; k < 3; k++)
          buf[3 * (y * n + x) + k] *= s;
      }
  }
  void actor(double t, int cam, double steps) {
    V red{146, 27, 19}, black{21, 22, 22}, metal{196, 173, 110};
    shadow();
    double stride = sin(steps * PI), bob = 8 * abs(stride) + 1.2 * sin(3 * t),
           sway = 12 * stride + 2 * sin(2 * t);
    double lean = 0, hit = 0;
    for (double a : {5.2, 5.6, 6.25})
      hit += exp(-sq((t - a) / .085));
    for (int s : {-1, 1}) {
      double step = 123 * stride * s, lift = 37 * max(0., s * stride);
      V foot{75. * s, 943 - lift, step};
      mesh(32, 43, {30, 32, 31}, 8, [=](double a, double b) {
        double r = 73 - 23 * b + 4 * sin(45 * b + 3 * sin(a * 6)) +
                   2 * sin(68 * b + a * 15);
        a *= 2 * PI;
        return V{77. * s + r * cos(a), 394 + (550 - lift) * b,
                 step * b - 45 * sin(PI * b) * abs(stride) + r * sin(a)};
      });
      ball(foot + V{0, 0, -36}, {57, 34, 101}, black, 53);
      ball(foot + V{0, 20, -36}, {58, 14, 106}, {12, 10, 9});
    }
    auto coat = [=](double u, double v) {
      double a = 2 * PI * u,
             fold = sin(11 * a + 2 * sin(5 * v + a) + .2 * sin(11 * v)) * .57 +
                    .32 * sin(17 * a + sin(11 * v + 3 * a)) +
                    .16 * cos(29 * a + 5 * v);
      double shoulder = smooth(v / .113), hem = pow(v, 2),
             f = (6 + 21 * v) * fold + 2 * sin(39 * a + 17 * v) +
                 2.5 * sin(83 * v + 9 * sin(2 * a + 5 * v));
      double r = 93 + 66 * shoulder + 40 * hem + f;
      return V{(sway + sin(6 * a) * 3) * (1 - v * .5) + r * sin(a),
               -55 + bob + 662 * v + v * v * 11 * sin(5 * a + 3 * v),
               -(76 + 28 * shoulder + 49 * hem + f) * cos(a) +
                   22 * stride * sin(a) * v};
    };
    mesh(126, 114, red, 98, coat);
    for (int i = 1; i <= 8; i++) {
      V a = coat(0, i * .102);
      ball(a + V{0, 0, -5}, {5, 5, 4}, {69, 53, 48}, 135);
    }
    mesh(5, 90, {81, 16, 11}, 81, [=](double a, double b) {
      return coat(.007 + .011 * a, b) + V{0, 0, -4};
    });
    // Hood is open towards local -Z. Concentric cross-sections roll in around
    // the face.
    double headY = -101 + bob + lean + 4 * sin(2 * t) + hit * 5;
    V head{sway + 5 * sin(.91 * t), headY, -24 - lean * .31};
    mesh(108, 70, {151, 32, 23}, 101, [=](double u, double v) {
      double a = 2 * PI * u, angle = .05 + 2.32 * v, rad = sin(angle),
             k = cos(angle),
             f = 3 * sin(13 * a + 5 * v) + 2 * sin(26 * a + v * 9) +
                 1.8 * sin(41 * v + 4 * sin(5 * a));
      return head + V{(113 + f) * rad * sin(a),
                      -(144 + f) * rad * cos(a) + 32 * (1 - v),
                      138 * k - 28 * rad * cos(a)};
    });
    mesh(108, 28, {85, 15, 12}, 61, [=](double u, double v) {
      double a = u * 2 * PI, f = 3 * sin(13 * a + 5) + 2 * sin(26 * a + 9);
      return head + V{(84 + f + 6 * sin(PI * v) - 14 * v) * sin(a),
                      -(106 + f + 6 * sin(PI * v) - 15 * v) * cos(a),
                      -92 - 20 * cos(a) - 11 * sin(PI * v) + 27 * v};
    });
    ball(head + V{0, 0, -5}, {89, 114, 78}, {8, 6, 6}, .5);
    for (int s : {-1, 1}) {
      double knock =
          s == -1 ? smooth((t - 4) / .8) * (1 - smooth((t - 6.5) / 1.2)) : 0;
      V shoulder{s * 144. + sway, -13 + bob, 0},
          elbow{s * 201. + sway, 188 - 66 * knock + bob,
                14 - 126 * knock + stride * s * 36};
      V hand{s * 219. + sway, 384 + bob - 441 * knock,
             -53 + stride * s * 85 - 158 * knock - 83 * hit * knock};
      auto sleeve = [=](double a, double v) {
        double z = smooth((v - .34) / .32),
               r = 54 + 9 * (1 - v) +
                   4 * sin(76 * v + 5 * sin(6.28 * a + v * 6)) +
                   2.6 * cos(30 * a + 26 * v) + 2 * sin(123 * v + a * 23);
        r *= .58 + .42 * smooth(v / .09);
        V p = shoulder + (elbow - shoulder) * (2 * v),
          q = elbow + (hand - elbow) * (2 * v - 1);
        a *= 2 * PI;
        double b = -knock * z * 2.7;
        return p * (1 - z) + q * z +
               V{r * sin(a), -r * cos(a) * sin(b), r * cos(a) * cos(b)};
      };
      mesh(54, 85, red, 106, sleeve);
      ball(hand, {34, 45, 38}, {43, 32, 26}, 17);
      for (int i = 0; i < 4; i++)
        ball(hand + V{8. * s, 11. + i * 8, -23}, {29, 8, 16}, {57, 39, 34}, 19);
      if (s != 1)
        continue;
      int count = cam == 603 ? 2 : 1;
      for (int i = 0; i < count; i++) {
        V off{(i - .5 * (count - 1)) * 116 + 11 * sin(4 * t), 0,
              24 * sin(4.5 * t)};
        for (int j : {-1, 1})
          rod(hand, hand + off + V{j * 56., 103, 0}, 5, {177, 179, 156}, 62);
        mesh(64, 45, {174, 174, 157}, 95, [=](double u, double v) {
          double a = 2 * PI * u, r = 52 + 19 * sin(v * PI) +
                                     8 * cos(17 * a + 5 * v) +
                                     3 * cos(32 * a + 2 * sin(7 * v));
          if (count == 1)
            r *= .77 + .13 * sin(5 * a + v * 3);
          return hand + off +
                 V{r * sin(a) + 7 * sin(11 * v + a),
                   94 + 170 * v + 10 * cos(6 * a + v),
                   r * cos(a) * (count == 1 ? .36 : .92)};
        });
        if (count == 2) {
          ball(hand + off + V{0, 255, 0}, {62, 13, 64}, {165, 146, 117});
          continue;
        }
        double jig = sin(t * 19) * (4 + 32 * exp(-sq((t - 4.76) / .36)) +
                                    28 * exp(-sq((t - 7.76) / .32)) +
                                    28 * exp(-sq((t - 8.15) / .4)));
        V key = hand + V{68 + jig, 36, -47};
        rod(hand, key, 3, metal);
        mesh(48, 9, metal, 178, [=](double a, double b) {
          a *= 2 * PI;
          b *= 2 * PI;
          return key + V{cos(a) * (26 + 4 * sin(b)), sin(a) * (26 + 4 * sin(b)),
                         4 * cos(b)};
        });
        for (int j : {-1, 0, 1}) {
          V top = key + V{16. * j, 20, -7. * j},
            end = top + V{20. * j + jig, 72. + 10 * j, -5};
          ball(top, {12, 13, 5}, metal, 177);
          rod(top, end, 5, metal, 207);
          rod(end, end + V{12, -2, 0}, 5, metal);
          rod(end + V{0, -12, 0}, end + V{8, -13, 0}, 4, metal);
        }
      }
    }
  }
};
extern "C" void paint(unsigned char *buf, int n, double t, int camera, double x,
                      double z, double yaw, double steps) {
  Scene s{
      n, buf, vector<float>(n * n, 9999), x, z, cos(PI * yaw), sin(PI * yaw)};
  s.actor(t, camera, steps);
}
