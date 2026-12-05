.class public final Lcom/gameloft/glf/GL2JNILib;
.super Ljava/lang/Object;
.source "GL2JNILib.java"


# static fields
.field private static final TAG:Ljava/lang/String; = "GLF"

.field private static sCalibratingGyro:Z

.field static sColorBits:I

.field static sCoverage:I

.field static sDepthBits:I

.field private static sGyroCalibrationStart:J

.field static sResourcePath:Ljava/lang/String;

.field static sSamples:I

.field static sStencilBits:I


# direct methods
.method static constructor <clinit>()V
    .locals 1

    .line 27
    const/16 v0, 0x18

    sput v0, Lcom/gameloft/glf/GL2JNILib;->sColorBits:I

    .line 28
    sput v0, Lcom/gameloft/glf/GL2JNILib;->sDepthBits:I

    .line 29
    const/4 v0, 0x0

    sput v0, Lcom/gameloft/glf/GL2JNILib;->sStencilBits:I

    .line 30
    sput v0, Lcom/gameloft/glf/GL2JNILib;->sSamples:I

    .line 31
    sput v0, Lcom/gameloft/glf/GL2JNILib;->sCoverage:I

    .line 32
    const/4 v0, 0x0

    sput-object v0, Lcom/gameloft/glf/GL2JNILib;->sResourcePath:Ljava/lang/String;

    return-void
.end method

.method private constructor <init>()V
    .locals 0

    .line 37
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static BrowserLaunch(Ljava/lang/String;II)V
    .locals 0

    .line 209
    new-instance p1, Ljava/lang/StringBuilder;

    invoke-direct {p1}, Ljava/lang/StringBuilder;-><init>()V

    const-string p2, "browser spento: "

    invoke-virtual {p1, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    const-string p1, "GLF"

    invoke-static {p1, p0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 210
    return-void
.end method

.method public static GLLiveLaunch(I)V
    .locals 1

    .line 199
    const-string p0, "GLF"

    const-string v0, "GLLive spento"

    invoke-static {p0, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 200
    return-void
.end method

.method public static GLLiveNotifyTrophy(I)V
    .locals 0

    .line 202
    return-void
.end method

.method public static GetDeviceFirmware()Ljava/lang/String;
    .locals 1

    .line 175
    sget-object v0, Landroid/os/Build$VERSION;->RELEASE:Ljava/lang/String;

    return-object v0
.end method

.method public static GetDeviceName()Ljava/lang/String;
    .locals 1

    .line 171
    sget-object v0, Landroid/os/Build;->MODEL:Ljava/lang/String;

    return-object v0
.end method

.method public static GetKeyboardText()[B
    .locals 1

    .line 194
    const/4 v0, 0x0

    return-object v0
.end method

.method public static GetManufacturer()Ljava/lang/String;
    .locals 1

    .line 167
    sget-object v0, Landroid/os/Build;->MANUFACTURER:Ljava/lang/String;

    return-object v0
.end method

.method public static GetWindowHeight()I
    .locals 1

    .line 159
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindowHeight()I

    move-result v0

    return v0
.end method

.method public static GetWindowWidth()I
    .locals 1

    .line 155
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindowWidth()I

    move-result v0

    return v0
.end method

.method public static IGPLaunch(ILjava/lang/String;)V
    .locals 0

    .line 205
    const-string p0, "GLF"

    const-string p1, "IGP spento"

    invoke-static {p0, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 206
    return-void
.end method

.method public static native InitViewSettings()V
.end method

.method public static IsKeyboardVisible()I
    .locals 1

    .line 190
    const/4 v0, 0x0

    return v0
.end method

.method public static SetOrientation(I)V
    .locals 0

    .line 163
    invoke-static {p0}, Lcom/gameloft/glf/GL2JNIActivity;->SetOrientation(I)V

    .line 164
    return-void
.end method

.method public static ShowKeyboard(ILjava/lang/String;I)V
    .locals 0

    .line 187
    return-void
.end method

.method public static SwapBuffer()V
    .locals 1

    .line 104
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    .line 105
    if-eqz v0, :cond_0

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIView;->swapBuffers()V

    .line 106
    :cond_0
    return-void
.end method

.method public static native accelerometerEvent(FFF)V
.end method

.method public static createView()V
    .locals 2

    .line 73
    const-string v0, "GLF"

    const-string v1, "createView"

    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 74
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->createView()V

    .line 75
    return-void
.end method

.method public static native destroy()V
.end method

.method public static enableAccelerometer(ZF)V
    .locals 2

    .line 109
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "enableAccelerometer "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(F)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " Hz"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    const-string v1, "GLF"

    invoke-static {v1, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 110
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0, p0, p1}, Lcom/gameloft/glf/GL2JNIActivity;->enableAccelerometer(ZF)V

    .line 111
    return-void
.end method

.method public static enableGyroscope(ZF)V
    .locals 2

    .line 114
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "enableGyroscope "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(F)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " Hz"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    const-string v1, "GLF"

    invoke-static {v1, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 115
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0, p0, p1}, Lcom/gameloft/glf/GL2JNIActivity;->enableGyroscope(ZF)V

    .line 116
    return-void
.end method

.method public static exitGame()V
    .locals 0

    .line 183
    invoke-static {}, Lcom/gameloft/glf/GL2JNIActivity;->exitGame()V

    .line 184
    return-void
.end method

.method public static getDeviceLanguage()Ljava/lang/String;
    .locals 1

    .line 179
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getGyroCalibrationStartTime()J
    .locals 2

    .line 128
    sget-wide v0, Lcom/gameloft/glf/GL2JNILib;->sGyroCalibrationStart:J

    return-wide v0
.end method

.method public static native getNumExtraContext()I
.end method

.method public static getResource(Ljava/lang/String;)[B
    .locals 5

    .line 139
    const-string v0, "."

    invoke-virtual {p0, v0}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    const/4 v1, 0x1

    if-eqz v0, :cond_0

    invoke-virtual {p0, v1}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object p0

    .line 140
    :cond_0
    const-class v0, Lcom/gameloft/glf/GL2JNILib;

    invoke-virtual {v0, p0}, Ljava/lang/Class;->getResourceAsStream(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v0

    .line 142
    if-nez v0, :cond_2

    :try_start_0
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v0

    const-string v2, "/"

    invoke-virtual {p0, v2}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v2

    if-eqz v2, :cond_1

    invoke-virtual {p0, v1}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v1

    goto :goto_0

    :cond_1
    move-object v1, p0

    :goto_0
    invoke-virtual {v0, v1}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v0

    .line 143
    :cond_2
    new-instance v1, Ljava/io/ByteArrayOutputStream;

    invoke-direct {v1}, Ljava/io/ByteArrayOutputStream;-><init>()V

    .line 144
    const/16 v2, 0x4000

    new-array v2, v2, [B

    .line 145
    :goto_1
    invoke-virtual {v0, v2}, Ljava/io/InputStream;->read([B)I

    move-result v3

    if-lez v3, :cond_3

    const/4 v4, 0x0

    invoke-virtual {v1, v2, v4, v3}, Ljava/io/ByteArrayOutputStream;->write([BII)V

    goto :goto_1

    .line 146
    :cond_3
    invoke-virtual {v0}, Ljava/io/InputStream;->close()V

    .line 147
    invoke-virtual {v1}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B

    move-result-object p0
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    return-object p0

    .line 148
    :catch_0
    move-exception v0

    .line 149
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "getResource "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    const-string v0, ": non trovata"

    invoke-virtual {p0, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    const-string v0, "GLF"

    invoke-static {v0, p0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 150
    const/4 p0, 0x0

    return-object p0
.end method

.method public static native gyroscopeEvent(FFF)V
.end method

.method public static native init()V
.end method

.method public static native initGL()V
.end method

.method public static isCalibratingGyro()Z
    .locals 1

    .line 124
    sget-boolean v0, Lcom/gameloft/glf/GL2JNILib;->sCalibratingGyro:Z

    return v0
.end method

.method public static native keyboardEvent(IZ)V
.end method

.method public static native lowBattery()V
.end method

.method public static native nativeKeyboardEnabled(ZZ)V
.end method

.method public static native nativeSetDoubleDn(Z)V
.end method

.method public static native nativeSetDoubleUp(Z)V
.end method

.method public static native nativeSetMogaConnected(I)V
.end method

.method public static native nativeSetTouchPadDT(FFI)V
.end method

.method public static native nativeSetTouchPadDTLeft(FFI)V
.end method

.method public static native nativeSetTouchPadDirections(ZZZZZZZZZ)V
.end method

.method public static native nativeSetTouchPadSprint(FFI)V
.end method

.method public static native nativeSetTouchPadTouchEvent(IFFI)V
.end method

.method public static native orientationChanged(I)V
.end method

.method public static native processTouchpadAsPointer(ILandroid/view/ViewParent;Z)Z
.end method

.method public static resetGyroCalibration()V
    .locals 0

    .line 131
    return-void
.end method

.method public static native resize(II)V
.end method

.method public static setCalibratingGyro(Z)V
    .locals 2

    .line 119
    sput-boolean p0, Lcom/gameloft/glf/GL2JNILib;->sCalibratingGyro:Z

    .line 120
    if-eqz p0, :cond_0

    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v0

    sput-wide v0, Lcom/gameloft/glf/GL2JNILib;->sGyroCalibrationStart:J

    .line 121
    :cond_0
    return-void
.end method

.method public static setCurrentContext(I)Z
    .locals 1

    .line 98
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    .line 99
    if-eqz v0, :cond_0

    invoke-virtual {v0, p0}, Lcom/gameloft/glf/GL2JNIView;->setCurrentContext(I)Z

    move-result p0

    if-eqz p0, :cond_0

    const/4 p0, 0x1

    goto :goto_0

    :cond_0
    const/4 p0, 0x0

    :goto_0
    return p0
.end method

.method public static native setNumExtraContext(I)V
.end method

.method public static native setPaths(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
.end method

.method public static setResourcePath(Ljava/lang/String;)V
    .locals 0

    .line 134
    sput-object p0, Lcom/gameloft/glf/GL2JNILib;->sResourcePath:Ljava/lang/String;

    .line 135
    return-void
.end method

.method public static setViewSettings(IIIII)V
    .locals 2

    .line 88
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "setViewSettings "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p4}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    const-string v1, "GLF"

    invoke-static {v1, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 89
    sput p0, Lcom/gameloft/glf/GL2JNILib;->sColorBits:I

    .line 90
    sput p1, Lcom/gameloft/glf/GL2JNILib;->sDepthBits:I

    .line 91
    sput p2, Lcom/gameloft/glf/GL2JNILib;->sStencilBits:I

    .line 92
    sput p3, Lcom/gameloft/glf/GL2JNILib;->sSamples:I

    .line 93
    sput p4, Lcom/gameloft/glf/GL2JNILib;->sCoverage:I

    .line 94
    return-void
.end method

.method public static setupPaths()V
    .locals 7

    .line 79
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->gameDataDir()Ljava/lang/String;

    move-result-object v0

    .line 80
    sget-object v1, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v1}, Lcom/gameloft/glf/GL2JNIActivity;->getFilesDir()Ljava/io/File;

    move-result-object v1

    invoke-virtual {v1}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;

    move-result-object v1

    .line 81
    sget-object v2, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v2}, Lcom/gameloft/glf/GL2JNIActivity;->getCacheDir()Ljava/io/File;

    move-result-object v2

    invoke-virtual {v2}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;

    move-result-object v2

    .line 82
    filled-new-array {v0, v1, v2}, [Ljava/lang/String;

    move-result-object v3

    const/4 v4, 0x0

    :goto_0
    const/4 v5, 0x3

    if-ge v4, v5, :cond_0

    aget-object v5, v3, v4

    new-instance v6, Ljava/io/File;

    invoke-direct {v6, v5}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    invoke-virtual {v6}, Ljava/io/File;->mkdirs()Z

    add-int/lit8 v4, v4, 0x1

    goto :goto_0

    .line 83
    :cond_0
    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "setupPaths "

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    const-string v4, " "

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    const-string v4, "GLF"

    invoke-static {v4, v3}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 84
    invoke-static {v0, v1, v2}, Lcom/gameloft/glf/GL2JNILib;->setPaths(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V

    .line 85
    return-void
.end method

.method public static native stateChanged(Z)V
.end method

.method public static native step()V
.end method

.method public static native touchEvent(IIII)V
.end method
