#version 450

out vec4 out_color;

layout(location = 0) uniform int iSample;
layout(location = 1) uniform int iPass;
layout(location = 2) uniform ivec2 _iResolution;
layout(location = 3) uniform sampler2D iChannel0;
layout(location = 4) uniform sampler2D iChannel1;
layout(location = 5) uniform vec2 _iLastSourceOffset;
layout(location = 6) uniform float _iPerBeatH;
layout(location = 7) uniform float _iIncreasingH;
layout(location = 8) uniform float _iTMax;
layout(location = 9) uniform float _iPerBeatFeedback;
layout(location = 10) uniform float _iIncreasingFeedback;
layout(location = 11) uniform float _iScene;
layout(location = 12) uniform float _iPalette;
layout(location = 13) uniform float iFadeToBlack;
layout(location = 14) uniform float _iSourceCount;
layout(location = 15) uniform float _iFeedbackIntensity;
layout(location = 16) uniform float _iSourceRadius;
layout(location = 17) uniform float _iJump;
// layout(location = 14) uniform float _iColorRotation;

// Returns [0..254]
//[
float rawscale(float u) {
    return round((u + 1.) / 4. * 256) - 2.;
}

float rescale_float(float u) {
    return rawscale(u) / 254.;
}

int rescale_int(float u) {
    return int(rawscale(u));
}
vec2 rescale_vec2(vec2 u) {
    return vec2(
        rescale_float(u.x),
        rescale_float(u.y)
    );
}
//]


const int SCENE_COUNT = 6;
const int PALETTE_COUNT = 5;
vec2 iResolution = vec2(_iResolution);
vec2 iLastSourceOffset = rescale_vec2(_iLastSourceOffset);
vec2 iSimulationParameters = vec2(
    mix(
        rescale_float(_iIncreasingH),
        _iPerBeatH,
        .5
    ),
    rescale_float(_iTMax)
);
float iFeedbackAmount = mix(
    _iPerBeatFeedback,
    rescale_float(_iIncreasingFeedback),
    .5
);
int iScene = rescale_int(_iScene) % SCENE_COUNT;
// int iColorRotation = rescale_int(_iColorRotation);
int iPalette = rescale_int(_iPalette) % PALETTE_COUNT;
// float iFadeToBlack = rescale_float(_iFadeToBlack);
int iSourceCount = rescale_int(_iSourceCount);
float iFeedbackIntensity = rescale_float(_iFeedbackIntensity);
float iSourceRadius = rescale_float(_iSourceRadius);
float iMixedFeedbackAmount = iFeedbackAmount;
float iJump = rescale_float(_iJump);
// vec2 ratio = iResolution / 3.;
// vec4 iParam = (round(.5 * (iParamUnscaled + 1.) * 255.) - 2.) / 256.;
// vec4 iParam = (((round(.5 * (iParamUnscaled + 1) * 256.) - 2.) * .5 - 1.) / 256.);
// vec4 iOffset = (round(.5 * (iOffsetUnscaled + 1.) * 255.) - 2.) / 256.;
// vec4 iOffset = ((round(.5 * (iOffsetUnscaled + 1) * 256.) - 2.) * .5 - 1.) / 256.;
// float iKickScale = (round(.5 * (iKickScaleUnscaled + 1) * 256.) - 2.) / 256.;

// float iKickScale = .1;
// vec4 iParam = vec4(.1);
// vec4 iOffset = vec4(.1);

const vec3 c = vec3(1,0,-1);
float iTime = float(iSample) / 44100.;

// Created by David Hoskins and licensed under MIT.
// See https://www.shadertoy.com/view/4djSRW.
// vec2->float hash function
float hash12(vec2 p)
{
	vec3 p3  = fract(vec3(p.xyx) * .1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// Low-Frequency noise (value-type)
float lfnoise(vec2 t)
{
    vec2 i = floor(t);
    t = fract(t);
    t = smoothstep(c.yy, c.xx, t);
    vec2 v1 = vec2(hash12(i), hash12(i+c.xy)), 
        v2 = vec2(hash12(i+c.yx), hash12(i+c.xx));
    v1 = c.zz+2.*mix(v1, v2, t.y);
    return mix(v1.x, v1.y, t.x);
}

// Multi-frequency fractal noise stack
float mfnoise(vec2 x, float d, float b, float e)
{
    float n = 0.;
    float a = 1., nf = 0., buf;
    for(float f = d; f<b; f *= 2.)
    {
        n += a*lfnoise(f*x);
        a *= e;
        nf += 1.;
    }
    return n * (1.-e)/(1.-pow(e, nf));
}


/* Double pendulum parameters */
float l1 = 2.;
float l2 = 1.;
float m1 = 3.5;
float m2 = 0.1;
float g = 9.81;
/* Magnet single pendulum parameters */
const int MAX_SOURCE_COUNT = 32;
int SOURCE_COUNT = iSourceCount % MAX_SOURCE_COUNT;
vec2 xtilde[MAX_SOURCE_COUNT];
float ttilde[MAX_SOURCE_COUNT];
float omega0 = 0.5;
float alpha = 0.2;
float d = 0.3;

//runge kutta params
float h = log(mix(exp(1.e-1), exp(3.e-2), iSimulationParameters.x));
float tmax = mix(0., 32., iSimulationParameters.y);
/*
float h = 1.2e-1;
float tmax = 32.;
*/

//math params
float pi = 3.14159;

// const int iScene = int(round(iParam.w * 256.)) % SCENE_COUNT;
const int SCENE_DOUBLE_SIMPLE = 0;
const int SCENE_DOUBLE_COMPLEX = 1;
const int SCENE_SINGLE_MAGNET = 2;
const int SCENE_FARBRAUSCH_LOGO = 3;
const int SCENE_RINGS = 4;
const int SCENE_MFNOISE = 5;
// int iScene = SCENE_SINGLE_MAGNET;

// int iPalette = int(round(iParam.x * 256.)) % PALETTE_COUNT;
// const int PALETTE_TRIP = 0;
const int PALETTE_SUNSET_2 = 0;
const int PALETTE_REDGREEN = 1;
const int PALETTE_SUNSET = 2;
const int PALETTE_PINK_TURQOISE = 3;
const int PALETTE_BROWN = 4;
// int iPalette = PALETTE_REDGREEN;

const int PASS_SCENE = 0;
const int PASS_FEEDBACK = 1;
const int PASS_POST = 2;

// Distance to line segment
float dlinesegment(vec2 x, vec2 p1, vec2 p2)
{
    vec2 da = p2-p1;
    return length(x-mix(p1, p2, clamp(dot(x-p1, da)/dot(da,da),0.,1.)));
}

// Compute distance to regular polygon
float dpolygon(vec2 x, float N)
{
    float d = 2.0*pi/N,
        t = mod(acos(x.x/length(x)), d)-0.5*d;
    return -0.5+length(x)*cos(t)/cos(0.5*d);
}

float dfarbrausch(vec2 x)
{
    //x += vec2(.1,0.);
    //x *= 1.2;
    
    return abs(min(
        min(
            min(
                min(
                    dlinesegment(x,vec2(-.65,.05),vec2(-.5,.05)),
                    dlinesegment(x,vec2(-.5,.05),vec2(-.2,-.49))
                ),
                min(
                    dlinesegment(x,vec2(-.2,-.49),vec2(-.0,-.49)),
                    dlinesegment(x,vec2(-.0,-.49),vec2(-.27,.0))
                )
            ),
            min(
                min(
                    dlinesegment(x,vec2(-.07,0.),vec2(-.27,.0)),
                    dlinesegment(x,vec2(.2,-.49),vec2(-.07,.0))
                ),
                min(
                    dlinesegment(x,vec2(.4,-.49),vec2(.13,.0)),
                    dlinesegment(x,vec2(.4,-.49),vec2(.2,-.49))
                )
            )
        ),
        min(
            min(
                min(
                    dlinesegment(x,vec2(.33,0.),vec2(.13,.0)),
                    dlinesegment(x,vec2(.33,0.),vec2(.51,-.33))
                ),
                min(
                    dlinesegment(x,vec2(.6,-.15),vec2(.51,-.33)),
                    dlinesegment(x,vec2(.53,0.),vec2(.6,-.15))
                )
            ),
            min(
                min(
                    dlinesegment(x,vec2(.7,0.),vec2(.53,.0)),
                    dlinesegment(x,vec2(.7,0.),vec2(.68,-.04))
                )
                ,
                min(
                    dpolygon(5.*(x+vec2(.3,.65)),6.),
                    dpolygon(5.*(x+vec2(-.5,.65)),6.)
                )/5.
            )
        )
    )) - .02;
}

float sm(float d) {
    return smoothstep(1.5/iResolution.y, -1.5/iResolution.y, d);
}

/* system of differential equations */
vec4 f(vec4 t)
{
    // if(iScene == SCENE_DOUBLE_SIMPLE) {
    //     float dt = t.y - t.x;
    //     float m = m2 + m1;
    //     vec2 cs = vec2(cos(dt), sin(dt));
    //     vec2 cst = sin(t.xy);
    //     return vec4(
    //         t.zw,
    //         (
    //             cs.x*g*m2*cst.y
    //             -g*m*cst.x
    //             +cs.x*cs.y*l1*m2*t.z*t.z
    //             +cs.y*l2*m2*t.w*t.w
    //         )/(cs.y*cs.y*l1*m2+l1*m1),
    //         -(
    //             g*m*cst.y
    //             -cs.x*g*m*cst.x
    //             +cs.y*l1*m*t.z*t.z
    //             +cs.x*cs.y*l2*m2*t.w*t.w
    //         )/(cs.y*cs.y*l2*m2+l2*m1)
    //     );
    // }
    // if(iScene == SCENE_DOUBLE_COMPLEX) {
    //     float p0w = (l1*l1*(m1+m2*pow(sin(t.x-t.y),2.)));
    //     float C1 = t.z*t.w*sin(t.x-t.y)/p0w;
    //     float C2 = (l2*l2*m2*t.z*t.z+l1*l1*(m1+m2)*t.w*t.w-l1*l2*m2*t.z*t.w*cos(t.x-t.y))*sin(2.*(t.x-t.y))/(2.*p0w*p0w);
        
    //     return vec4(
    //         (l2*t.z-l1*t.w*cos(t.x-t.y))/(l1*p0w),
    //         (l1*(m1+m2)*t.w-l2*m2*t.z*cos(t.x-t.y))/(l2*m2*p0w),
    //         -(m1+m2)*g*l1*sin(t.x)-C1+C2,
    //         -m2*g*l2*sin(t.y)+C1-C2
    //     );
    // }
    if(iScene == SCENE_SINGLE_MAGNET) {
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
    /* Note (@LeStahl): This breaks the shader minifier if removed! */
    // else return c.yyyy;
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
    return (fragCoord.xy - .5 * iResolution.xy) / iResolution.y;
}

void mainImageA( out vec4 fragColor, in vec2 fragCoord ) {
    //tmax +=  + floor(2.*iTime) * .2;

    vec2 dx = mix(c.xz, c.zx, round(iJump)) * 1./6. * vec2(iResolution.x / iResolution.y, 1.);
    for(int source_index = 0; source_index < SOURCE_COUNT - 1; ++source_index) {
        float phi = 2. * pi * float(source_index) / float(SOURCE_COUNT);
        xtilde[source_index] = iSourceRadius * vec2(cos(phi), sin(phi));
        ttilde[source_index] = 0.;
    }
    xtilde[SOURCE_COUNT - 1] = -1. + 2. * iLastSourceOffset.xy + .1*vec2(cos(iTime), sin(iTime));
    ttilde[SOURCE_COUNT - 1] = 0.;

    vec2 uv = coord(fragCoord) + dx;
    
    //*
    m1 = m1*(1.+sin(iTime));
    m2 = m2*(1.+cos(2.*iTime));
    
    l1 = l1*(1.+sin(iTime));
    l2 = l2*(1.+cos(3.*iTime));
    //*/
    /*
    m1 = exp(mix(log(1.e-2), log(2.), iOffset.z));
    m1 += m1 * 1.*sin(iTime);
    m2 = exp(mix(log(1.e-2), log(2.), iOffset.w));
    m2 += m2 * 1.*cos(2.*iTime);
    
    l1 = 2.+.1*sin(iTime);
    l2 = 1.+.1*cos(3.*iTime);
    */

    vec4 s0 = vec4((uv)*pi*2.,0,0);
    vec4 state = s0;
    float time = 0.;
    while(time < tmax) 
    {
        state = step_rk4(state);
        time += h;

        if(iScene == SCENE_SINGLE_MAGNET) {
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
    }

    float t = 0.;
    if(iScene == SCENE_SINGLE_MAGNET) {
        for(int source_index = 0; source_index < SOURCE_COUNT; ++source_index) {
            t += ttilde[source_index] * ttilde[source_index];
        }
        t = sqrt(t);
        
        const int n = 1;
        for(int i=0; i<n; ++i) {
            t = 4.*log(.2*abs(t));
        }
    } 
    // else {
    //     t = length(mod(state.xy + pi, 2. * pi) - pi);
        
    //     const int n = 4;
    //     for(int i=0; i<n; ++i) {
    //         t = log(2.e-1*abs(t));
    //     }
    // }
    // TODO: this could be parameters?
    // int n = int(mix(0., 10., iParam.w));
    // for(int i=0; i<n; ++i) {
    //     t = exp(mix(log(1.), log(100.), iOffset.z)) * log(exp(mix(log(1.e-2), log(1.), iOffset.w))*abs(t));
    // }
    
    /* use these for other scenes */
    
    vec2 x = (fragCoord - .5 * iResolution.xy) / iResolution.y; 
    
    // if(iScene == SCENE_FARBRAUSCH_LOGO) {
    //     float p = pi/6.;
    //     vec2 y = x - .04 * c.yx;
    //     float d = dfarbrausch(6.*mat2(cos(p), -sin(p), sin(p), cos(p))*y)- .02;
    //     t = .1 * pow(length(x), 2.) + .5*sm(d);
    // }
    // else if(iScene == SCENE_RINGS) {
    //     t = (.5+.5*sin(length(x)* 22. * pi - 1. * iTime)) / (1.+5.*length(x));
    // } else if(iScene == SCENE_MFNOISE) {
    //     // t = .5 + .5 * mfnoise(x, 4., 4.e2, iOffset.w);
    // }

    // TODO: Szene zeigen mit Pendel!

    /* end of other scenes */
    //+.6525329 * float(iColorRotation)
    t = fract(t);
    
    //t = fract(log(state.y));
    //if(time < tmax)
    // if(iPalette == PALETTE_TRIP) {
    //     fragColor.rgb = vec3(0.50,0.83,0.97)
    //         +t*(vec3(-6.20,-6.17,-3.57)
    //         +t*(vec3(38.71,34.22,6.78)
    //         +t*(vec3(-79.51,-138.95,22.48)
    //         +t*(vec3(95.74,312.27,-121.04)
    //         +t*(vec3(-82.56,-317.09,167.55)
    //         +t*(vec3(33.58,115.75,-72.30)
    //     ))))));
    // }
    if(iPalette == PALETTE_SUNSET_2) {
        fragColor.rgb = vec3(0.08,0.05,0.09)
            +t*(vec3(3.52,3.82,2.35)
            +t*(vec3(-14.40,-40.28,-25.36)
            +t*(vec3(87.99,192.89,127.63)
            +t*(vec3(-244.67,-380.23,-263.88)
            +t*(vec3(267.83,325.77,238.54)
            +t*(vec3(-100.26,-101.93,-79.30)
        ))))));
    }
    if(iPalette == PALETTE_REDGREEN) {
        fragColor.rgb = vec3(1.06,0.90,0.42)
            +t*(vec3(-10.93,0.76,0.01)
            +t*(vec3(58.05,-6.98,15.99)
            +t*(vec3(-176.48,-12.69,-94.07)
            +t*(vec3(293.04,63.85,190.98)
            +t*(vec3(-236.34,-70.10,-165.36)
            +t*(vec3(72.59,25.19,52.39)
        ))))));
    }
    if(iPalette == PALETTE_SUNSET) {
        fragColor.rgb = vec3(-0.04,-0.03,-0.04)
            +t*(vec3(9.32,6.45,6.57)
            +t*(vec3(-34.97,-70.37,-46.45)
            +t*(vec3(78.68,370.56,193.78)
            +t*(vec3(-111.76,-832.21,-421.64)
            +t*(vec3(83.54,816.11,429.60)
            +t*(vec3(-24.70,-290.63,-161.90)
        ))))));
    }
    if(iPalette == PALETTE_PINK_TURQOISE) {
        fragColor.rgb = vec3(0.18,-0.04,0.12)
            +t*(vec3(-6.11,4.95,-0.72)
            +t*(vec3(74.77,-64.38,17.68)
            +t*(vec3(-211.67,331.53,-69.34)
            +t*(vec3(211.24,-694.71,126.87)
            +t*(vec3(-50.67,633.85,-114.27)
            +t*(vec3(-17.83,-211.28,39.78)
        ))))));
    }
    if(iPalette == PALETTE_BROWN) {
        fragColor.rgb = vec3(0.54,0.66,0.71)
            +t*(vec3(-3.61,-9.81,-11.94)
            +t*(vec3(16.13,78.98,97.49)
            +t*(vec3(-87.45,-325.97,-379.33)
            +t*(vec3(268.76,665.33,714.73)
            +t*(vec3(-331.94,-628.14,-626.28)
            +t*(vec3(138.20,219.48,205.06)
        ))))));
    }
    fragColor = clamp(fragColor, 0., 1.);
}

void mainImageB( out vec4 fragColor, in vec2 fragCoord )
{
    vec2 uv = fragCoord.xy / iResolution.xy;
    vec2 ex = normalize(vec2(1. / iResolution.x, 0.));
   	vec2 ey = normalize(vec2(0., 1. / iResolution.y));
    vec2 d = 2. * vec2(
        texture(iChannel1, uv + ex).x - texture(iChannel1, uv - ex).x,
        texture(iChannel1, uv + ey).x - texture(iChannel1, uv - ey).x
    ) / mix(2.,8., iFeedbackIntensity) / vec2(ex.x, ey.y) - 1. + 1.3 * iFeedbackIntensity;
    
    float ca = .6;
    //vec2 v = mat2(cos(iTime), sin(iTime), -sin(iTime), cos(iTime)) * d; //vec2(d.y, -d.x);
    vec2 v = normalize(vec2(
        mfnoise(uv + iTime * c.xx + 3337., 12., 12.e2, ca),
        mfnoise(uv + iTime * c.xx + 4337., 12., 12.e2, ca)
    )) * d;
    vec2 off = vec2(
        mfnoise(uv + iTime * c.xx, 12., 12.e2, ca),
        mfnoise(uv + iTime * c.xx + 1337., 12., 12.e2, ca)
    );
    
    float speed = .9 + 4. * iFeedbackAmount;
    float fade = 0.01;
    fragColor = (1. - fade) * texture(iChannel1, uv - (v + off) / iResolution.xy * speed) ;
    fragColor -= .03* (2. * hash12(fragCoord) - 1.);

    fragColor = mix(
        fragColor, // * .89,
        texture(iChannel0, fragCoord / iResolution.xy),
        iFeedbackAmount
    );
    // fragColor = texture(iChannel0, fragCoord / iResolution.xy);
}

void mainImageC( out vec4 fragColor, in vec2 fragCoord )
{
    vec2 uvn = fragCoord.xy/iResolution.xy;
    fragColor = texture(iChannel1, uvn);
    
    // Edge glow
    /*
    vec2 unit = 1./iResolution.xy;
    vec4 col11 = texture(iChannel0, uvn - unit),
        col13 = texture(iChannel0, uvn + unit*c.xz),
        col31 = texture(iChannel0, uvn + unit*c.zx),
        col33 = texture(iChannel0, uvn + unit),
        x = col33 -col11 -3.* texture(iChannel3, uvn + unit*c.yz) -col13 + col31 + 3.*texture(iChannel3, uvn + unit*c.yx),
        y = col33 -col11 -3.* texture(iChannel3, uvn + unit*c.zy) -col31 + col13 + 3.*texture(iChannel3, uvn + unit*c.xy);
    fragColor += .3*((abs(y) + abs(x)));
    //*/

    // Grain.
    fragColor += .025 * (2. * hash12(1.e2 * uvn) - 1.);

    // Vignette.
    uvn *=  1. - uvn.yx;
    fragColor *= pow(uvn.x*uvn.y * 15., .2);
    // fragColor = texture(iChannel0, fragCoord.xy/iResolution.xy);
}

void main() {
    if(iPass == PASS_SCENE) {
        mainImageA(out_color, gl_FragCoord.xy);
        // out_color = vec4(1,step(0., length((gl_FragCoord.xy - .5 * iResolution.xy) / iResolution.y) - .5),0,1);
    }
    else if(iPass == PASS_FEEDBACK) {
        mainImageB(out_color, gl_FragCoord.xy);
    //     // out_color = texture(iChannel0, gl_FragCoord.xy / iResolution.xy);
    //     // out_color = vec4(1,1,0,1);
    }
    // // else out_color = texture(iChannel1, gl_FragCoord.xy / iResolution.xy);
    else if(iPass == PASS_POST) {
        mainImageC(out_color, gl_FragCoord.xy);
    // //     // out_color = vec4(0,1,1,1);
    }
    // else {
    // // out_color = vec4(float(iScene) / float(SCENE_COUNT),0,0,1);
    // if(iScene == int(iResolution.x)) {
        // out_color = vec4(1, 0, 0, 1);
    // }

    out_color *= iFadeToBlack;
    // out_color = vec4(iFeedbackAmount.x, 0, 0, 1);

}
