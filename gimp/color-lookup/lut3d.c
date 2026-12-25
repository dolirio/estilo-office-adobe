/* Aplica uma LUT 3D (interpolacao tetraedrica) em pixels RGBA float. */
#ifdef _WIN32
#define EX __declspec(dllexport)
#else
#define EX __attribute__((visibility("default")))
#endif
static float cl(float v){ return v > 0.f ? (v < 1.f ? v : 1.f) : 0.f; }   /* NaN vira 0 */
EX void aplicar(float *p, long long n, const float *L, int N){
  for(long long i = 0; i < n; i++, p += 4){
    float x[3]; int q[3]; const int s[3] = {3, 3*N, 3*N*N};
    for(int c = 0; c < 3; c++){ x[c] = cl(p[c])*(N-1); q[c] = (int)x[c]; if(q[c] > N-2) q[c] = N-2; x[c] -= q[c]; }
    const float *b = L + q[0]*s[0] + q[1]*s[1] + q[2]*s[2];
    int o[3] = {0, 1, 2}, t;                                   /* ordena as fracoes, da maior para a menor */
    if(x[o[0]] < x[o[1]]){ t = o[0]; o[0] = o[1]; o[1] = t; }
    if(x[o[1]] < x[o[2]]){ t = o[1]; o[1] = o[2]; o[2] = t; }
    if(x[o[0]] < x[o[1]]){ t = o[0]; o[0] = o[1]; o[1] = t; }
    const float *b1 = b + s[o[0]], *b2 = b1 + s[o[1]], *b3 = b2 + s[o[2]];
    float w0 = 1-x[o[0]], w1 = x[o[0]]-x[o[1]], w2 = x[o[1]]-x[o[2]], w3 = x[o[2]];
    for(int c = 0; c < 3; c++) p[c] = w0*b[c] + w1*b1[c] + w2*b2[c] + w3*b3[c];
  }
}
