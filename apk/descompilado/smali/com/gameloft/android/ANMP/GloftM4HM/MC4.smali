.class public final Lcom/gameloft/android/ANMP/GloftM4HM/MC4;
.super Lcom/gameloft/glf/GL2JNIActivity;
.source "MC4.java"


# static fields
.field public static final MAIN_OBB:Ljava/lang/String; = "main.1100.com.gameloft.android.ANMP.GloftM4HM.obb"

.field public static final PATCH_OBB:Ljava/lang/String; = "patch.12222.com.gameloft.android.ANMP.GloftM4HM.obb"

.field private static final TAG:Ljava/lang/String; = "MC4"

.field static c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

.field private static sArchitecture:I

.field private static sMicroArchitecture:I

.field private static sProcessors:I

.field private static sSocialsInitialized:Z


# direct methods
.method static constructor <clinit>()V
    .locals 1

    .line 47
    const/4 v0, 0x0

    sput v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sProcessors:I

    .line 48
    sput v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sArchitecture:I

    .line 49
    sput v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sMicroArchitecture:I

    return-void
.end method

.method public constructor <init>()V
    .locals 0

    .line 37
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIActivity;-><init>()V

    return-void
.end method

.method public static CheckOffensiveWords(Ljava/lang/String;)Z
    .locals 9

    .line 294
    sget-object v0, Ljava/util/Locale;->ROOT:Ljava/util/Locale;

    invoke-virtual {p0, v0}, Ljava/lang/String;->toUpperCase(Ljava/util/Locale;)Ljava/lang/String;

    move-result-object p0

    .line 295
    const-string v0, "badwords"

    const-string v1, "badwords2"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v0

    const/4 v1, 0x0

    move v2, v1

    :goto_0
    const/4 v3, 0x2

    if-ge v2, v3, :cond_3

    aget-object v3, v0, v2

    .line 296
    sget-object v4, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v4}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getResources()Landroid/content/res/Resources;

    move-result-object v4

    sget-object v5, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v5}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getPackageName()Ljava/lang/String;

    move-result-object v5

    const-string v6, "array"

    invoke-virtual {v4, v3, v6, v5}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I

    move-result v3

    .line 297
    if-nez v3, :cond_0

    goto :goto_2

    .line 298
    :cond_0
    sget-object v4, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v4}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getResources()Landroid/content/res/Resources;

    move-result-object v4

    invoke-virtual {v4, v3}, Landroid/content/res/Resources;->getStringArray(I)[Ljava/lang/String;

    move-result-object v3

    array-length v4, v3

    move v5, v1

    :goto_1
    if-ge v5, v4, :cond_2

    aget-object v6, v3, v5

    .line 299
    invoke-virtual {p0}, Ljava/lang/String;->length()I

    move-result v7

    invoke-virtual {v6}, Ljava/lang/String;->length()I

    move-result v8

    if-ne v7, v8, :cond_1

    invoke-virtual {p0, v6}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v6

    if-eqz v6, :cond_1

    const/4 p0, 0x1

    return p0

    .line 298
    :cond_1
    add-int/lit8 v5, v5, 0x1

    goto :goto_1

    .line 295
    :cond_2
    :goto_2
    add-int/lit8 v2, v2, 0x1

    goto :goto_0

    .line 301
    :cond_3
    return v1
.end method

.method public static Exit()V
    .locals 2

    .line 320
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    new-instance v1, Lcom/gameloft/android/ANMP/GloftM4HM/MC4$1;

    invoke-direct {v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4$1;-><init>()V

    invoke-virtual {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 327
    return-void
.end method

.method public static GameLaunchTracking()V
    .locals 0

    .line 379
    return-void
.end method

.method public static GetGooglePlusUsernameByID(Ljava/lang/String;)Ljava/lang/String;
    .locals 0

    .line 412
    const-string p0, ""

    return-object p0
.end method

.method public static InitSocials()V
    .locals 1

    .line 370
    sget-boolean v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sSocialsInitialized:Z

    if-eqz v0, :cond_0

    return-void

    .line 371
    :cond_0
    invoke-static {}, Lcom/gameloft/GLSocialLib/PlatformAndroid;->nativeInit()V

    .line 372
    invoke-static {}, Lcom/gameloft/GLSocialLib/facebook/FacebookAndroidGLSocialLib;->nativeInit()V

    .line 373
    invoke-static {}, Lcom/gameloft/GLSocialLib/GameAPI/GameAPIAndroidGLSocialLib;->nativeInit()V

    .line 374
    const/4 v0, 0x1

    sput-boolean v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sSocialsInitialized:Z

    .line 375
    return-void
.end method

.method public static IsWifiEnabled()I
    .locals 1

    .line 278
    const/4 v0, 0x1

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->hasTransport(I)Z

    move-result v0

    return v0
.end method

.method public static IsWifiOr3GEnabled()I
    .locals 3

    .line 282
    const/4 v0, 0x1

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->hasTransport(I)Z

    move-result v1

    if-nez v1, :cond_1

    const/4 v1, 0x0

    invoke-static {v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->hasTransport(I)Z

    move-result v2

    if-eqz v2, :cond_0

    goto :goto_0

    :cond_0
    move v0, v1

    :cond_1
    :goto_0
    return v0
.end method

.method public static SetPreserveContext(Z)V
    .locals 0

    .line 355
    return-void
.end method

.method public static ShowAlert(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
    .locals 1

    .line 352
    new-instance p2, Ljava/lang/StringBuilder;

    invoke-direct {p2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v0, "alert: "

    invoke-virtual {p2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p2

    invoke-virtual {p2, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    const-string p2, " / "

    invoke-virtual {p0, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    const-string p1, "MC4"

    invoke-static {p1, p0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 353
    return-void
.end method

.method public static allowCheats()Z
    .locals 6

    .line 310
    const/4 v0, 0x0

    :try_start_0
    const-string v1, "android.os.SystemProperties"

    invoke-static {v1}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v1

    .line 311
    const-string v2, "1"

    const-string v3, "get"

    const/4 v4, 0x1

    new-array v4, v4, [Ljava/lang/Class;

    const-class v5, Ljava/lang/String;

    aput-object v5, v4, v0

    invoke-virtual {v1, v3, v4}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v1

    const-string v3, "debug.mc4.cheats"

    filled-new-array {v3}, [Ljava/lang/Object;

    move-result-object v3

    const/4 v4, 0x0

    invoke-virtual {v1, v4, v3}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v1

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0
    :try_end_0
    .catch Ljava/lang/ReflectiveOperationException; {:try_start_0 .. :try_end_0} :catch_0

    return v0

    .line 312
    :catch_0
    move-exception v1

    .line 313
    return v0
.end method

.method public static downloadWelcomeScreen(I)V
    .locals 0

    .line 391
    return-void
.end method

.method public static fillUrlParams(Ljava/lang/String;I)Ljava/lang/String;
    .locals 0

    .line 388
    return-object p0
.end method

.method public static generateHit(Ljava/lang/String;)V
    .locals 0

    .line 381
    return-void
.end method

.method public static generateHitCustomerCare(Ljava/lang/String;Ljava/lang/String;)V
    .locals 0

    .line 383
    return-void
.end method

.method public static getArchitecture()I
    .locals 1

    .line 165
    sget v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sArchitecture:I

    return v0
.end method

.method public static getBuildVersion()I
    .locals 1

    .line 192
    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    return v0
.end method

.method public static getCountry()Ljava/lang/String;
    .locals 1

    .line 196
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getCountry()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getGeneration()I
    .locals 5

    .line 183
    :try_start_0
    const-string v0, "android.os.SystemProperties"

    invoke-static {v0}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v0

    .line 184
    const-string v1, "get"

    const/4 v2, 0x1

    new-array v2, v2, [Ljava/lang/Class;

    const-class v3, Ljava/lang/String;

    const/4 v4, 0x0

    aput-object v3, v2, v4

    invoke-virtual {v0, v1, v2}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v0

    const-string v1, "debug.mc4.generation"

    filled-new-array {v1}, [Ljava/lang/Object;

    move-result-object v1

    const/4 v2, 0x0

    invoke-virtual {v0, v2, v1}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Ljava/lang/String;

    .line 185
    invoke-virtual {v0}, Ljava/lang/String;->isEmpty()Z

    move-result v1

    if-nez v1, :cond_0

    invoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v0
    :try_end_0
    .catch Ljava/lang/ReflectiveOperationException; {:try_start_0 .. :try_end_0} :catch_0
    .catch Ljava/lang/NumberFormatException; {:try_start_0 .. :try_end_0} :catch_0

    return v0

    .line 187
    :cond_0
    goto :goto_0

    .line 186
    :catch_0
    move-exception v0

    .line 188
    :goto_0
    const/4 v0, 0x3

    return v0
.end method

.method public static getGyroMode()I
    .locals 1

    .line 214
    const/4 v0, 0x0

    return v0
.end method

.method public static getGyroSensibility()I
    .locals 1

    .line 218
    const/4 v0, 0x0

    return v0
.end method

.method public static getIMEI()Ljava/lang/String;
    .locals 1

    .line 204
    const-string v0, ""

    return-object v0
.end method

.method public static getMainFileLocation()Ljava/lang/String;
    .locals 2

    .line 153
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    sget-object v1, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->gameDataDir()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "/"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "main.1100.com.gameloft.android.ANMP.GloftM4HM.obb"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getMasterVolume()I
    .locals 3

    .line 267
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    const-string v1, "audio"

    invoke-virtual {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/media/AudioManager;

    .line 268
    const/4 v1, 0x3

    invoke-virtual {v0, v1}, Landroid/media/AudioManager;->getStreamVolume(I)I

    move-result v2

    mul-int/lit8 v2, v2, 0x64

    invoke-virtual {v0, v1}, Landroid/media/AudioManager;->getStreamMaxVolume(I)I

    move-result v0

    div-int/2addr v2, v0

    return v2
.end method

.method public static getMicroArchitecture()I
    .locals 1

    .line 169
    sget v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sMicroArchitecture:I

    return v0
.end method

.method public static getPassword()Ljava/lang/String;
    .locals 1

    .line 402
    const-string v0, ""

    return-object v0
.end method

.method public static getPatchFileLocation()Ljava/lang/String;
    .locals 2

    .line 157
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    sget-object v1, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->gameDataDir()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "/"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "patch.12222.com.gameloft.android.ANMP.GloftM4HM.obb"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getProcessorNum()I
    .locals 1

    .line 161
    sget v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sProcessors:I

    return v0
.end method

.method public static getSDFolder()Ljava/lang/String;
    .locals 1

    .line 149
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    invoke-virtual {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->gameDataDir()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getUserAgent()Ljava/lang/String;
    .locals 1

    .line 200
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/Device;->getUserAgent()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getUsername()Ljava/lang/String;
    .locals 1

    .line 398
    const-string v0, ""

    return-object v0
.end method

.method public static hasGyroscope()Z
    .locals 2

    .line 208
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    const-string v1, "sensor"

    invoke-virtual {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/hardware/SensorManager;

    .line 209
    if-eqz v0, :cond_0

    const/4 v1, 0x4

    invoke-virtual {v0, v1}, Landroid/hardware/SensorManager;->getDefaultSensor(I)Landroid/hardware/Sensor;

    move-result-object v0

    if-eqz v0, :cond_0

    const/4 v0, 0x1

    goto :goto_0

    :cond_0
    const/4 v0, 0x0

    :goto_0
    return v0
.end method

.method private static hasTransport(I)Z
    .locals 3

    .line 286
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    const-string v1, "connectivity"

    invoke-virtual {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/net/ConnectivityManager;

    .line 287
    const/4 v1, 0x0

    if-nez v0, :cond_0

    move-object v2, v1

    goto :goto_0

    :cond_0
    invoke-virtual {v0}, Landroid/net/ConnectivityManager;->getActiveNetwork()Landroid/net/Network;

    move-result-object v2

    .line 288
    :goto_0
    if-nez v2, :cond_1

    goto :goto_1

    :cond_1
    invoke-virtual {v0, v2}, Landroid/net/ConnectivityManager;->getNetworkCapabilities(Landroid/net/Network;)Landroid/net/NetworkCapabilities;

    move-result-object v1

    .line 289
    :goto_1
    if-eqz v1, :cond_2

    invoke-virtual {v1, p0}, Landroid/net/NetworkCapabilities;->hasTransport(I)Z

    move-result p0

    if-eqz p0, :cond_2

    const/4 p0, 0x1

    goto :goto_2

    :cond_2
    const/4 p0, 0x0

    :goto_2
    return p0
.end method

.method public static hideGPGSButton()V
    .locals 0

    .line 421
    return-void
.end method

.method public static hideParentButton()V
    .locals 0

    .line 425
    return-void
.end method

.method public static hideloading()V
    .locals 0

    .line 340
    return-void
.end method

.method public static hideloadingGameplay()V
    .locals 0

    .line 344
    return-void
.end method

.method public static invalidBackKey(Ljava/lang/String;)V
    .locals 0

    .line 333
    return-void
.end method

.method public static isAmazonWhiteList()Z
    .locals 1

    .line 239
    const/4 v0, 0x0

    return v0
.end method

.method public static isDeviceOpened()Z
    .locals 1

    .line 235
    const/4 v0, 0x0

    return v0
.end method

.method public static isHTCDevice()Z
    .locals 1

    .line 243
    const/4 v0, 0x0

    return v0
.end method

.method public static isHideGooglePlus()Z
    .locals 1

    .line 416
    const/4 v0, 0x1

    return v0
.end method

.method public static isHoneycombDevice()Z
    .locals 1

    .line 247
    const/4 v0, 0x0

    return v0
.end method

.method public static isKindleDevice()Z
    .locals 1

    .line 251
    const/4 v0, 0x0

    return v0
.end method

.method public static isKindleOne()Z
    .locals 1

    .line 255
    const/4 v0, 0x0

    return v0
.end method

.method public static isMogaConnected()I
    .locals 1

    .line 227
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->mode()I

    move-result v0

    return v0
.end method

.method public static isNexus7v2()Z
    .locals 1

    .line 259
    const/4 v0, 0x0

    return v0
.end method

.method public static isSamsung_P7100()Z
    .locals 1

    .line 263
    const/4 v0, 0x0

    return v0
.end method

.method public static isXperiaPlay()Z
    .locals 1

    .line 231
    const/4 v0, 0x0

    return v0
.end method

.method public static moveToBackground()V
    .locals 2

    .line 330
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->moveTaskToBack(Z)Z

    .line 331
    return-void
.end method

.method public static mustSwapButtons()Z
    .locals 1

    .line 222
    const/4 v0, 0x1

    return v0
.end method

.method public static native nativeExitGyroCalibration()V
.end method

.method public static native nativeGetGlliveParams()Ljava/lang/String;
.end method

.method public static native nativeLoginToMultiplayerUseGPGS()V
.end method

.method public static native nativeSetIsMogaConnected(I)Z
.end method

.method public static native pauseGame()V
.end method

.method private static readCpuInfo()V
    .locals 5

    .line 128
    const-string v0, "MC4"

    :try_start_0
    new-instance v1, Ljava/io/BufferedReader;

    new-instance v2, Ljava/io/FileReader;

    const-string v3, "/proc/cpuinfo"

    invoke-direct {v2, v3}, Ljava/io/FileReader;-><init>(Ljava/lang/String;)V

    invoke-direct {v1, v2}, Ljava/io/BufferedReader;-><init>(Ljava/io/Reader;)V
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_1

    .line 129
    :goto_0
    :try_start_1
    invoke-virtual {v1}, Ljava/io/BufferedReader;->readLine()Ljava/lang/String;

    move-result-object v2
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_0

    if-eqz v2, :cond_3

    .line 131
    :try_start_2
    const-string v3, "processor"

    invoke-virtual {v2, v3}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v3

    const/16 v4, 0x3a

    if-eqz v3, :cond_0

    invoke-virtual {v2, v4}, Ljava/lang/String;->indexOf(I)I

    move-result v3

    add-int/lit8 v3, v3, 0x1

    invoke-virtual {v2, v3}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v3

    invoke-static {v3}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v3

    add-int/lit8 v3, v3, 0x1

    sput v3, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sProcessors:I

    goto :goto_1

    .line 132
    :cond_0
    const-string v3, "CPU implementer"

    invoke-virtual {v2, v3}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v3

    if-eqz v3, :cond_1

    invoke-virtual {v2, v4}, Ljava/lang/String;->indexOf(I)I

    move-result v3

    add-int/lit8 v3, v3, 0x1

    invoke-virtual {v2, v3}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v3

    invoke-static {v3}, Ljava/lang/Integer;->decode(Ljava/lang/String;)Ljava/lang/Integer;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/Integer;->intValue()I

    move-result v3

    sput v3, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sArchitecture:I

    goto :goto_1

    .line 133
    :cond_1
    const-string v3, "CPU part"

    invoke-virtual {v2, v3}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v3

    if-eqz v3, :cond_2

    invoke-virtual {v2, v4}, Ljava/lang/String;->indexOf(I)I

    move-result v3

    add-int/lit8 v3, v3, 0x1

    invoke-virtual {v2, v3}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v3

    invoke-static {v3}, Ljava/lang/Integer;->decode(Ljava/lang/String;)Ljava/lang/Integer;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/Integer;->intValue()I

    move-result v3

    sput v3, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sMicroArchitecture:I
    :try_end_2
    .catch Ljava/lang/RuntimeException; {:try_start_2 .. :try_end_2} :catch_0
    .catchall {:try_start_2 .. :try_end_2} :catchall_0

    .line 136
    :cond_2
    :goto_1
    goto :goto_0

    .line 134
    :catch_0
    move-exception v3

    .line 135
    :try_start_3
    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "cpuinfo: "

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v0, v2}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_0

    goto :goto_1

    .line 138
    :cond_3
    :try_start_4
    invoke-virtual {v1}, Ljava/io/BufferedReader;->close()V
    :try_end_4
    .catch Ljava/io/IOException; {:try_start_4 .. :try_end_4} :catch_1

    .line 140
    goto :goto_3

    .line 128
    :catchall_0
    move-exception v2

    :try_start_5
    invoke-virtual {v1}, Ljava/io/BufferedReader;->close()V
    :try_end_5
    .catchall {:try_start_5 .. :try_end_5} :catchall_1

    goto :goto_2

    :catchall_1
    move-exception v1

    :try_start_6
    invoke-virtual {v2, v1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :goto_2
    throw v2
    :try_end_6
    .catch Ljava/io/IOException; {:try_start_6 .. :try_end_6} :catch_1

    .line 138
    :catch_1
    move-exception v1

    .line 139
    const-string v1, "cpuinfo non leggibile"

    invoke-static {v0, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 141
    :goto_3
    sget v1, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sProcessors:I

    if-nez v1, :cond_4

    invoke-static {}, Ljava/lang/Runtime;->getRuntime()Ljava/lang/Runtime;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/Runtime;->availableProcessors()I

    move-result v1

    sput v1, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sProcessors:I

    .line 142
    :cond_4
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "cpu: "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    sget v2, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sProcessors:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, " core, implementer 0x"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    sget v2, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sArchitecture:I

    invoke-static {v2}, Ljava/lang/Integer;->toHexString(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, ", part 0x"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    sget v2, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->sMicroArchitecture:I

    .line 143
    invoke-static {v2}, Ljava/lang/Integer;->toHexString(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    .line 142
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 144
    return-void
.end method

.method public static native resumeGame()V
.end method

.method public static savePassword(Ljava/lang/String;)V
    .locals 0

    .line 407
    return-void
.end method

.method public static saveUsername(Ljava/lang/String;)V
    .locals 0

    .line 405
    return-void
.end method

.method public static setBaseUrl(Ljava/lang/String;)V
    .locals 0

    .line 385
    return-void
.end method

.method public static native setCurrentOrientation(I)V
.end method

.method public static setMPLogout()V
    .locals 0

    .line 409
    return-void
.end method

.method public static setMasterVolume(I)V
    .locals 3

    .line 272
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    const-string v1, "audio"

    invoke-virtual {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/media/AudioManager;

    .line 273
    const/4 v1, 0x3

    invoke-virtual {v0, v1}, Landroid/media/AudioManager;->getStreamMaxVolume(I)I

    move-result v2

    mul-int/2addr v2, p0

    div-int/lit8 v2, v2, 0x64

    const/4 p0, 0x0

    invoke-virtual {v0, v1, v2, p0}, Landroid/media/AudioManager;->setStreamVolume(III)V

    .line 274
    return-void
.end method

.method public static setOrientationEnabled(Z)V
    .locals 0

    .line 357
    return-void
.end method

.method public static setSkipPurgeBuffers(I)V
    .locals 0

    .line 359
    return-void
.end method

.method public static showGPGSButton(ZFF)V
    .locals 0

    .line 419
    return-void
.end method

.method public static showKeyboard(II)V
    .locals 2

    .line 348
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "showKeyboard "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object p0

    const-string v0, " "

    invoke-virtual {p0, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    const-string p1, "MC4"

    invoke-static {p1, p0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 349
    return-void
.end method

.method public static showKindleBar(Z)V
    .locals 0

    .line 361
    return-void
.end method

.method public static showParentButton(I)V
    .locals 0

    .line 423
    return-void
.end method

.method public static showloading(I)V
    .locals 0

    .line 338
    return-void
.end method

.method public static showloadingGameplay()V
    .locals 0

    .line 342
    return-void
.end method

.method public static native splashScreenFunc(Ljava/lang/String;)V
.end method

.method public static startWelcomeBack()V
    .locals 0

    .line 395
    return-void
.end method

.method public static startWelcomeScreen(I)V
    .locals 0

    .line 393
    return-void
.end method


# virtual methods
.method public gameDataDir()Ljava/lang/String;
    .locals 1

    .line 123
    const/4 v0, 0x0

    invoke-virtual {p0, v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getExternalFilesDir(Ljava/lang/String;)Ljava/io/File;

    move-result-object v0

    .line 124
    if-eqz v0, :cond_0

    goto :goto_0

    :cond_0
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getFilesDir()Ljava/io/File;

    move-result-object v0

    :goto_0
    invoke-virtual {v0}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public native nativeGetKeyboardText()Ljava/lang/String;
.end method

.method public native nativeHandleKey(I)V
.end method

.method public native nativeHideKeyboard()V
.end method

.method public native nativeMC4Init()V
.end method

.method public native nativeonEditorAction(Ljava/lang/String;)Z
.end method

.method protected onActivityResult(IILandroid/content/Intent;)V
    .locals 1

    .line 104
    invoke-super {p0, p1, p2, p3}, Lcom/gameloft/glf/GL2JNIActivity;->onActivityResult(IILandroid/content/Intent;)V

    .line 105
    const/16 v0, 0xa

    if-ne p1, v0, :cond_0

    const/4 p1, -0x1

    if-ne p2, p1, :cond_0

    if-eqz p3, :cond_0

    const-string p1, "VideoDone"

    invoke-virtual {p3, p1}, Landroid/content/Intent;->hasExtra(Ljava/lang/String;)Z

    move-result p1

    if-eqz p1, :cond_0

    .line 106
    invoke-static {}, Lcom/gameloft/glf/GL2JNILib;->createView()V

    .line 108
    :cond_0
    return-void
.end method

.method protected onCreate(Landroid/os/Bundle;)V
    .locals 0

    .line 71
    sput-object p0, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->c:Lcom/gameloft/android/ANMP/GloftM4HM/MC4;

    .line 72
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->readCpuInfo()V

    .line 73
    invoke-super {p0, p1}, Lcom/gameloft/glf/GL2JNIActivity;->onCreate(Landroid/os/Bundle;)V

    .line 74
    return-void
.end method

.method protected onEngineStarted()V
    .locals 1

    .line 94
    invoke-static {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/iab/InAppBilling;->init(Landroid/content/Context;)V

    .line 95
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getMainFileLocation()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->setZipLocation(Ljava/lang/String;)V

    .line 96
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->Init()V

    .line 97
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->nativeMC4Init()V

    .line 98
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->playMovie()V

    .line 99
    return-void
.end method

.method protected onGamePause()V
    .locals 0

    .line 112
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->pauseGame()V

    .line 113
    return-void
.end method

.method protected onGameResume()V
    .locals 0

    .line 117
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->resumeGame()V

    .line 118
    return-void
.end method

.method protected onLibraryLoaded()V
    .locals 0

    .line 82
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/Device;->nativeInit()V

    .line 83
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/DataSharing;->nativeInit()V

    .line 84
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->nativeInit()V

    .line 85
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/SendInfo;->initMethods()V

    .line 86
    return-void
.end method
