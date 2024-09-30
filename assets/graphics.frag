#version 450

out vec4 out_color;

/* sample, resolution, frame */
uniform ivec4 i;
uniform sampler2D iScene;
uniform sampler2D iFeedback;
/* parameters */
uniform vec4 p;



float pi = 3.14159;
float r0 = 1. / sqrt(3.);
int SOURCE_COUNT = int(mix(2., 6., iParam0));
vec2 xtilde[6];
float ttilde[6];
float omega0 = 0.5;
float alpha = 0.2;
float d = 0.3;
float h = 1.2e-1;
float tmax = 32.;

vec4 f(vec4 t)
{
    vec4 result = vec4(
        t.zw,
        -omega0*omega0*t.xy-alpha*t.zw
    );
    for(int index = 0; index < SOURCE_COUNT; ++index) {
        vec2 dx = xtilde[index] - t.xy;
        result.zw += dx / pow(length(vec3(dx, d)), 3.);
    }
    return result;
}

vec4 step_rk4(vec4 tp)
{
    vec4 k1 = f(tp);
    vec4 k2 = f(tp + h/2.*k1);
    vec4 k3 = f(tp + h/2.*k2);
    vec4 k4 = f(tp + h*k3);
    return tp + h/6.*(k1+2.*k2+2.*k3+k4);
}

vec2 coord(vec2 fragCoord) {
    return (fragCoord.xy / iResolution.xy - .5) * 4.;
}

void main() {
    for(int source_index = 0; source_index < SOURCE_COUNT - 1; ++source_index) {
        float phi = 2. * pi * float(source_index) / float(SOURCE_COUNT);
        xtilde[source_index] = r0 * vec2(cos(phi), sin(phi));
    }
    xtilde[SOURCE_COUNT - 1] += .1*vec2(cos(iTime), sin(iTime));
    
    /* Plain coordinates. */
    vec2 uv = (gl_FragCoord.xy - .5 * iResolution.xy) / iResolution.y;
    /* Correct strobe line offset. */
    uv.y += 2. / iResolution.y * sign(uv.y);
    /* Offset using uniform. */
    uv += (2. * iOffset - 1.) * (vec2(20, 20) - vec2(-20, -20));

    /* Local transformations to fit effect size to others (per effect). */

    /* Rotate the effect. */
    float dp = 2. * pi * mix(0.0, 1.0, iOrientation);
    uv *= mat2(cos(dp), sin(dp), -sin(dp), cos(dp));
    /* Zoom the effect. */
    uv /= exp(mix(log(0.1), log(16.0), iZoom));

    // Debug code
    // vec2 RS = vec2(54,32);
    // uv = floor(RS*uv)/RS;
    // End of debug code

    vec2 fragCoord = uv * iResolution.y + .5 * iResolution.xy;

    uv = coord(fragCoord);
    vec4 state = vec4(uv,0,0);
    
    float time = 0.;
    while(time < tmax) 
    {
        state = step_rk4(state);
        time += h;
        
        int imin = -1;
        float dmin = 1.e6;
        for(int index = 0; index < SOURCE_COUNT; ++index) {
            float d = length(state.xy - xtilde[index]);
            if(d < dmin) {
                imin = index;
                dmin = d;
            }
        }
        ttilde[imin] += h;
    }
  
    float t = 0.;
    for(int source_index = 0; source_index < SOURCE_COUNT; ++source_index) {
        t += ttilde[source_index] * ttilde[source_index];
    }
    t = sqrt(t);
    //float t = ttilde[SOURCE_COUNT-1] / float(SOURCE_COUNT);// / meta.x * 16.;
    
    //*
    const int n = 1;
    for(int i=0; i<n; ++i) {
        t = 4.*log(.2*abs(t));
    }
    //*/
    
    t = fract(.51 + t);
    out_color.rgb = vec3(1.06,0.90,0.42)
        +t*(vec3(-10.93,0.76,0.01)
        +t*(vec3(58.05,-6.98,15.99)
        +t*(vec3(-176.48,-12.69,-94.07)
        +t*(vec3(293.04,63.85,190.98)
        +t*(vec3(-236.34,-70.10,-165.36)
        +t*(vec3(72.59,25.19,52.39)
    ))))));vec3(-0.03,-0.02,-0.10)
        +t*(vec3(5.96,1.80,4.44)
        +t*(vec3(-27.65,-21.72,-35.94)
        +t*(vec3(130.02,157.25,149.16)
        +t*(vec3(-315.67,-382.72,-297.86)
        +t*(vec3(326.81,376.81,277.87)
        +t*(vec3(-119.44,-131.49,-97.61)
    ))))));vec3(0.18,-0.04,0.12)
        +t*(vec3(-6.11,4.95,-0.72)
        +t*(vec3(74.77,-64.38,17.68)
        +t*(vec3(-211.67,331.53,-69.34)
        +t*(vec3(211.24,-694.71,126.87)
        +t*(vec3(-50.67,633.85,-114.27)
        +t*(vec3(-17.83,-211.28,39.78)
    ))))));vec3(1.06,0.90,0.42)
        +t*(vec3(-10.93,0.76,0.01)
        +t*(vec3(58.05,-6.98,15.99)
        +t*(vec3(-176.48,-12.69,-94.07)
        +t*(vec3(293.04,63.85,190.98)
        +t*(vec3(-236.34,-70.10,-165.36)
        +t*(vec3(72.59,25.19,52.39)
    ))))));vec3(0.50,0.83,0.97)
        +t*(vec3(-6.20,-6.17,-3.57)
        +t*(vec3(38.71,34.22,6.78)
        +t*(vec3(-79.51,-138.95,22.48)
        +t*(vec3(95.74,312.27,-121.04)
        +t*(vec3(-82.56,-317.09,167.55)
        +t*(vec3(33.58,115.75,-72.30)
    ))))));
    out_color.rgb = clamp(out_color.rgb, 0., 1.);
}
