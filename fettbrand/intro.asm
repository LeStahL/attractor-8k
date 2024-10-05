%define WIDTH 1920
%define HEIGHT 1080

%define UNIFORM_LOCATION_ISAMPLE 0
%define UNIFORM_LOCATION_IPASS 1
%define UNIFORM_LOCATION_IRESOLUTION 2
%define UNIFORM_LOCATION_ICHANNEL0 3
%define UNIFORM_LOCATION_ICHANNEL1 4
%define UNIFORM_LOCATION_ILASTSOURCEOFFSET 5
%define UNIFORM_LOCATION_IPERBEATH 6
%define UNIFORM_LOCATION_IINCREASINGH 7
%define UNIFORM_LOCATION_ITMAX 8
%define UNIFORM_LOCATION_IPERBEATFEEDBACK 9
%define UNIFORM_LOCATION_IINCREASINGFEEDBACK 10
%define UNIFORM_LOCATION_ISCENE 11
%define UNIFORM_LOCATION_IPALETTE 12
%define UNIFORM_LOCATION_IFADETOBLACK 13
%define UNIFORM_LOCATION_ISOURCECOUNT 14
%define UNIFORM_LOCATION_IFEEDBACKINTENSITY 15
%define UNIFORM_LOCATION_ISOURCERADIUS 16
%define UNIFORM_LOCATION_IJUMP 17

%define CDS_FULLSCREEN 0x4
%define PFD_DRAW_TO_WINDOW 0x4
%define PFD_TYPE_RGBA 0
%define PFD_SUPPORT_OPENGL 0x20
%define PFD_DOUBLEBUFFER 0x1
%define DM_PELSWIDTH 0x80000
%define DM_PELSHEIGHT 0x100000
%define WS_OVERLAPPED 0x00000000
%define WS_POPUP 0x80000000
%define WS_VISIBLE 0x10000000
%define WS_MAXIMIZE 0x01000000
 ; las/hg & manx/hg rule.
%define ATOM_STATIC 0xc019
%define GL_FRAGMENT_SHADER 0x8B30
%define PM_REMOVE 0x1
%define VK_ESCAPE 0x1B
%define WAVE_FORMAT_IEEE_FLOAT 0x3
%define WHDR_PREPARED 0x2
%define WAVE_MAPPER 0xFFFFFFFF
%define TIME_SAMPLES 0x2
%define GL_COLOR_ATTACHMENT0 0x8CE0
%define GL_TEXTURE0 0x84C0
%define GL_TEXTURE_MAG_FILTER 0x2800
%define GL_TEXTURE_MIN_FILTER 0x2801
%define GL_CLAMP 0x2900
%define GL_TEXTURE_WRAP_S 0x2802
%define GL_TEXTURE_WRAP_T 0x2803
%define GL_TEXTURE_2D 0x0DE1
%define GL_NEAREST 0x2600
%define GL_REPEAT 0x2901
%define GL_MIRRORED_REPEAT 0x8370
%define GL_LINEAR 0x2601
%define GL_FLOAT 0x1406
%define GL_RGBA32F 0x8814
%define GL_RGBA 0x1908
%define GL_FRAMEBUFFER 0x8D40
%define FILE_ATTRIBUTE_NORMAL 0x00000080
%define CREATE_ALWAYS 2
%define GENERIC_WRITE 0x40000000

; section _CreateFileA text
; _CreateFileA:
; 	extern _CreateFileA@28

; section _WriteFile text
; _WriteFile:
; 	extern _WriteFile@20

; section _CloseHandle text
; _CloseHandle:
; 	extern _CloseHandle@4

; section file bss
; file:
; 	resd 1

; section bytes_written bss
; bytes_written:
; 	resd 1

; section .data
; ; Change the filename over -DFILENAME="yourfilename.wav"
; filename:
; 	db "syncTracks", 0

section _ShowCursorA text
_ShowCursorA:
    extern _ShowCursor@4

section _PeekMessageA text
_PeekMessageA:
    extern _PeekMessageA@20

section _GetAsyncKeyState text
_GetAsyncKeyState:
    extern _GetAsyncKeyState@4

section _CreateWindowExA text
_CreateWindowExA:
    extern _CreateWindowExA@48

section _GetDC text
_GetDC:
    extern _GetDC@4

section _SetPixelFormat text
_SetPixelFormat:
    extern _SetPixelFormat@12

section _wglCreateContext text
_wglCreateContext:
    extern _wglCreateContext@4

section _wglMakeCurrent text
_wglMakeCurrent:
    extern _wglMakeCurrent@8

section _SwapBuffers text
_SwapBuffers:
    extern _SwapBuffers@4

section _wglGetProcAddress text
_wglGetProcAddress:
    extern _wglGetProcAddress@4

section _glRecti text
_glRecti:
    extern _glRecti@16

section _CreateThread text
_CreateThread:
    extern _CreateThread@24

section _Get_waveOutOpenDC text
_waveOutOpen:
    extern _waveOutOpen@24

section _waveOutWrite text
_waveOutWrite:
    extern _waveOutWrite@12

section _waveOutGetPosition text
_waveOutGetPosition:
    extern _waveOutGetPosition@12

section _ChangeDisplaySettings text
_ChangeDisplaySettingsA:
    extern _ChangeDisplaySettingsA@8

section _ChoosePixelFormat text
_ChoosePixelFormat:
    extern _ChoosePixelFormat@8

section _wlglGetProcAddress text
_wlglGetProcAddress:
    extern _wlglGetProcAddress@4

section _glGenTextures text
_glGenTextures:
    extern _glGenTextures@8

section _glBindTexture text
_glBindTexture:
    extern _glBindTexture@8

section _glTexParameteri text
_glTexParameteri:
    extern _glTexParameteri@12

section _glTexImage2D text
_glTexImage2D:
    extern _glTexImage2D@36

section _ExitProcess text
_ExitProcess:
    extern _ExitProcess@4

section _su_load_gmdls text
_su_load_gmdls:
    extern _su_load_gmdls@0

section _glDrawBuffer text
_glDrawBuffer:
    extern _glDrawBuffer@4

section shadersource text
%include "graphics.inc"
shadersource:
    dd _graphics_frag

section glcreateshaderprogramv data
glcreateshaderprogramv:
    db "glCreateShaderProgramv", 0

section gluseprogram data
gluseprogram:
    db "glUseProgram", 0

section gluniform1f data
gluniform1f:
    db "glUniform1f", 0

section gluniform1i data
gluniform1i:
    db "glUniform1i", 0

section gluniform2i data
gluniform2i:
    db "glUniform2i", 0

section gluniform4fv data
gluniform4fv:
    db "glUniform4fv", 0

section glgenframebuffers data
glgenframebuffers:
    db "glGenFramebuffers", 0

section glactivetexture data
glactivetexture:
    db "glActiveTexture", 0

section glbindframebuffer data
glbindframebuffer:
    db "glBindFramebuffer", 0

section glframebuffertexture2d data
glframebuffertexture2d:
    db "glFramebufferTexture2D", 0

section gluniform4f data
gluniform4f:
    db "glUniform4f", 0

section gluniform2f data
gluniform2f:
    db "glUniform2f", 0

section msg bss
msg:
    resd 1
message:
    resd 7

section pixelformat data
pixelformat:
    dw (pixelformat_end - pixelformat)
    dw 1
    dd PFD_DRAW_TO_WINDOW | PFD_SUPPORT_OPENGL | PFD_DOUBLEBUFFER
    db PFD_TYPE_RGBA
    db 32
    times 6 db 0
    db 8
    times 3 dw 0
    db 32
    times 4 dd 0
pixelformat_end:

section devmode data
devmode:
    times 9 dd 0
    dw (devmode_end - devmode)
    dw 0
    dd DM_PELSWIDTH | DM_PELSHEIGHT
    times 16 dd 0
width:
    dd WIDTH
height:
    dd HEIGHT
    times 2 dd 0
devmode_end:

%define MANGLED
%include "music.inc"
section sound_buffer bss
sound_buffer:
	resd SU_BUFFER_LENGTH

%define SYNC_DELAY 0
section _syncBuf bss
    global _syncBuf
_syncBuf:
    resd (SYNC_DELAY >> 8) * SU_NUMSYNCS + SU_SYNCBUFFER_LENGTH

section wave_out_handle bss
wave_out_handle:
	resd 1

section wave_format data
wave_format:
%ifdef SU_SAMPLE_FLOAT
	dw WAVE_FORMAT_IEEE_FLOAT
%else ; SU_SAMPLE_FLOAT
	dw WAVE_FORMAT_PCM
%endif ; SU_SAMPLE_FLOAT
	dw SU_CHANNEL_COUNT
	dd SU_SAMPLE_RATE 
	dd SU_SAMPLE_SIZE * SU_SAMPLE_RATE * SU_CHANNEL_COUNT
	dw SU_SAMPLE_SIZE * SU_CHANNEL_COUNT
	dw SU_SAMPLE_SIZE * 8
	dw 0

section wave_header data
wave_header:
	dd sound_buffer
	dd SU_LENGTH_IN_SAMPLES * SU_SAMPLE_SIZE * SU_CHANNEL_COUNT
	times 2 dd 0
	dd WHDR_PREPARED
	times 4 dd 0
wave_header_end:

section mmtime data
mmtime:
	dd TIME_SAMPLES
sample:
	times 2 dd 0
mmtime_end:

section textures bss
textures:
    resd 2

section framebuffers bss
framebuffers:
    resd 3

section hdc bss
hdc:
    resd 1

section entry text
    global _WinMainCRTStartup
_WinMainCRTStartup:

    ; Prepare the synth    
%ifdef SU_LOAD_GMDLS
    call _su_load_gmdls@0
%endif ; SU_LOAD_GMDLS

    ; Render the track in the background
    times 2 push 0
	push sound_buffer
	push _su_render_song@4
	times 2 push 0
	call _CreateThread@24

    ; Enter fullscreen mode
    push CDS_FULLSCREEN
    push devmode
    call _ChangeDisplaySettingsA@8

    ; Hide the cursor
    push 0
    call _ShowCursor@4

    ; Create the window
    times 8 push 0
    push WS_OVERLAPPED | WS_POPUP | WS_VISIBLE | WS_MAXIMIZE
    push 0
    push ATOM_STATIC
    push 0
    call _CreateWindowExA@48

    ; Get device context
    push eax
    call _GetDC@4
    mov dword [hdc], eax

    ; Choose and set pixel format
    push pixelformat
    push dword [hdc]
    call _ChoosePixelFormat@8
    push pixelformat
    push eax
    push dword [hdc]
	call _SetPixelFormat@12

    ; Create OpenGL context and make current
    push dword [hdc]
    call _wglCreateContext@4
    push eax
    push dword [hdc]
    call _wglMakeCurrent@8

    ; Load OpenGL extensions
    push glcreateshaderprogramv
    call _wglGetProcAddress@4
    mov dword [glcreateshaderprogramv], eax

    push gluseprogram
    call _wglGetProcAddress@4
    mov dword [gluseprogram], eax

    push gluniform1f
    call _wglGetProcAddress@4
    mov dword [gluniform1f], eax

    push gluniform1i
    call _wglGetProcAddress@4
    mov dword [gluniform1i], eax

    push gluniform2i
    call _wglGetProcAddress@4
    mov dword [gluniform2i], eax

    push gluniform4fv
    call _wglGetProcAddress@4
    mov dword [gluniform4fv], eax

    push glgenframebuffers
    call _wglGetProcAddress@4
    mov dword [glgenframebuffers], eax

    push glactivetexture
    call _wglGetProcAddress@4
    mov dword [glactivetexture], eax

    push glbindframebuffer
    call _wglGetProcAddress@4
    mov dword [glbindframebuffer], eax

    push glframebuffertexture2d
    call _wglGetProcAddress@4
    mov dword [glframebuffertexture2d], eax

    push gluniform4f
    call _wglGetProcAddress@4
    mov dword [gluniform4f], eax

    push gluniform2f
    call _wglGetProcAddress@4
    mov dword [gluniform2f], eax

    ; Create shader program from source and use it immediately
    push shadersource
    push 1
    push GL_FRAGMENT_SHADER
    call dword [glcreateshaderprogramv]
    push eax
    call dword [gluseprogram]

    ; Generate textures
    push textures
    push 2
    call _glGenTextures@8

    ; Generate framebuffers
    push framebuffers
    push 2
    call dword [glgenframebuffers]

    ; Texture setup loop
    mov ebp, 0
texture_setup_loop:

    ; ((PFNGLACTIVETEXTUREPROC)wglGetProcAddress("glActiveTexture"))(GL_TEXTURE0 + i);
    mov eax, GL_TEXTURE0 ; eax = GL_TEXTURE0
    add eax, ebp ; eax = GL_TEXTURE0 + ebp
    push eax
    call dword [glactivetexture]

    ; glBindTexture(GL_TEXTURE_2D, texture);
    push dword [textures + 4 * ebp]
    push GL_TEXTURE_2D
    call _glBindTexture@8

	; glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    push GL_LINEAR
    push GL_TEXTURE_MAG_FILTER
    push GL_TEXTURE_2D
    call _glTexParameteri@12

	; glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    push GL_LINEAR
    push GL_TEXTURE_MIN_FILTER
    push GL_TEXTURE_2D
    call _glTexParameteri@12

	; glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT);
    push GL_MIRRORED_REPEAT
    push GL_TEXTURE_WRAP_S
    push GL_TEXTURE_2D
    call _glTexParameteri@12
    
	; glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT);
    push GL_MIRRORED_REPEAT
    push GL_TEXTURE_WRAP_T
    push GL_TEXTURE_2D
    call _glTexParameteri@12

    ; glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, WIDTH, HEIGHT, 0, GL_RGBA, GL_FLOAT, 0);
    push 0
    push GL_FLOAT
    push GL_RGBA
    push 0
    push HEIGHT
    push WIDTH
    push GL_RGBA32F
    push 0
    push GL_TEXTURE_2D
    call _glTexImage2D@36

    ; ((PFNGLBINDFRAMEBUFFERPROC)wglGetProcAddress("glBindFramebuffer"))(GL_FRAMEBUFFER, framebuffers[i]);
    push dword [framebuffers + 4 * ebp]
    push GL_FRAMEBUFFER
    call dword [glbindframebuffer]

    ; ((PFNGLFRAMEBUFFERTEXTURE2DPROC)wglGetProcAddress("glFramebufferTexture2D"))(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, textures[i], 0);
    push 0
    push dword [textures + 4 * ebp]
    push GL_TEXTURE_2D
    push GL_COLOR_ATTACHMENT0
    push GL_FRAMEBUFFER
    call dword [glframebuffertexture2d]

    ; Set channel uniform.
    mov eax, ebp
    push eax
    add eax, UNIFORM_LOCATION_ICHANNEL0
    push eax
    call dword [gluniform1i]

    inc ebp
    cmp ebp, 2
    jl texture_setup_loop

    ; Set resolution uniform
    push dword [height]
    push dword [width]
    push UNIFORM_LOCATION_IRESOLUTION
    call dword [gluniform2i]

    ; Play the track
    times 3 push 0
	push wave_format
	push WAVE_MAPPER
	push wave_out_handle
	call _waveOutOpen@24

	push wave_header_end - wave_header
	push wave_header
	push dword [wave_out_handle]
	call _waveOutWrite@12

main_loop:
    ; Determine current playback time.
    push mmtime_end - mmtime
    push mmtime
    push dword [wave_out_handle]
    call _waveOutGetPosition@12

    ; Set time uniform
    push dword [sample]
    push UNIFORM_LOCATION_ISAMPLE
    call dword [gluniform1i]

    ; get current sync track value:
    ; determine parameter index from sync track value
    ; Note (@LeStahL): gluniform4fv sucks hairy balls and
    ; hurensohnschniedelscheiße worked for 8h straight not a single bit
    ; fuckthishit.
    ; &syncBuf[((MMTime.u.sample + SYNC_DELAY) >> 8) * SU_NUMSYNCS]
    mov ebp, dword [sample] ; ebp = sample
    add ebp, SYNC_DELAY ; ebp = sample + SYNC_DELAY
    shr ebp, 8 ; ebp = (sample + SYNC_DELAY) >> 8
    mov eax, SU_NUMSYNCS ; eax = SU_NUMSYNCS
    mul ebp ; eax = SU_NUMSYNCS * ebp = SU_NUMSYNCS * ((sample + SYNC_DELAY) >> 8)
    lea ebp, dword [_syncBuf + 4 * eax]

    push dword [ebp + 4]
    push dword [ebp]
    push UNIFORM_LOCATION_ILASTSOURCEOFFSET
    call dword [gluniform2f]
    add ebp, 8

    push dword [ebp]
    push UNIFORM_LOCATION_IPERBEATH
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IINCREASINGH
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_ITMAX
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IPERBEATFEEDBACK
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IINCREASINGFEEDBACK
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_ISCENE
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IPALETTE
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IFADETOBLACK
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_ISOURCECOUNT
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IFEEDBACKINTENSITY
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_ISOURCERADIUS
    call dword [gluniform1f]
    add ebp, 4

    push dword [ebp]
    push UNIFORM_LOCATION_IJUMP
    call dword [gluniform1f]
    add ebp, 4

    mov ebp, 0
texture_draw_loop:
    ; Bind correct framebuffer
    push dword [framebuffers + 4 * ebp]
    push GL_FRAMEBUFFER
    call dword [glbindframebuffer]

    ; Set pass uniform
    push ebp
    push UNIFORM_LOCATION_IPASS
    call dword [gluniform1i]

    ; glRecti(-1, -1, 1, 1);
    times 2 push dword 1
    times 2 push dword -1
    call _glRecti@16

    inc ebp
    cmp ebp, 3
    jl texture_draw_loop

    ; SwapBuffers(hDC);
    push dword [hdc]
    call _SwapBuffers@4

    push byte PM_REMOVE
    times 4 push byte 0
    call _PeekMessageA@20
    
    ; Stall until escape.
    push VK_ESCAPE
    call _GetAsyncKeyState@4

    cmp eax, 0
    je main_loop

    ; ; Now we open the file and save the sync track.
	; push 0x0
	; push FILE_ATTRIBUTE_NORMAL
	; push CREATE_ALWAYS
	; push 0x0
	; push 0x0
	; push GENERIC_WRITE
	; push filename
	; call _CreateFileA@28
	; mov dword [file], eax
	
	; ; There we write the actual samples
	; push 0x0
	; push bytes_written
	; push (SYNC_DELAY >> 8) * SU_NUMSYNCS + SU_SYNCBUFFER_LENGTH
	; push _syncBuf
	; push dword [file]
	; call _WriteFile@20
	
	; push dword [file]
	; call _CloseHandle@4

    ; Exit
    push 0
    call _ExitProcess@4
