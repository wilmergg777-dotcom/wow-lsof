.class public final Lcom/gameloft/glot/PortingJNI;
.super Ljava/lang/Object;
.source "PortingJNI.java"


# direct methods
.method private constructor <init>()V
    .locals 0

    .line 14
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static GetBarrels()[I
    .locals 1

    .line 20
    const/4 v0, 0x4

    new-array v0, v0, [I

    return-object v0
.end method

.method public static Init(Landroid/content/Context;)V
    .locals 0

    .line 16
    return-void
.end method

.method public static getAndroidID()Ljava/lang/String;
    .locals 1

    .line 60
    const-string v0, ""

    return-object v0
.end method

.method public static getCPUSerial()Ljava/lang/String;
    .locals 1

    .line 64
    const-string v0, ""

    return-object v0
.end method

.method public static getDeviceCarrier()Ljava/lang/String;
    .locals 1

    .line 44
    const-string v0, ""

    return-object v0
.end method

.method public static getDeviceCountry()Ljava/lang/String;
    .locals 1

    .line 36
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getCountry()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getDeviceFirmware()Ljava/lang/String;
    .locals 1

    .line 28
    sget-object v0, Landroid/os/Build$VERSION;->RELEASE:Ljava/lang/String;

    return-object v0
.end method

.method public static getDeviceLanguage()Ljava/lang/String;
    .locals 1

    .line 32
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getDeviceName()Ljava/lang/String;
    .locals 1

    .line 24
    sget-object v0, Landroid/os/Build;->MODEL:Ljava/lang/String;

    return-object v0
.end method

.method public static getDeviceRegion()Ljava/lang/String;
    .locals 1

    .line 40
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getCountry()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getIdentifier()Ljava/lang/String;
    .locals 1

    .line 56
    const-string v0, ""

    return-object v0
.end method

.method public static getMac()Ljava/lang/String;
    .locals 1

    .line 68
    const-string v0, ""

    return-object v0
.end method

.method public static getSerial()Ljava/lang/String;
    .locals 1

    .line 72
    const-string v0, ""

    return-object v0
.end method

.method public static getSerialNo()Ljava/lang/String;
    .locals 1

    .line 76
    const-string v0, ""

    return-object v0
.end method

.method public static getSystemUpTimeMillis()J
    .locals 2

    .line 48
    invoke-static {}, Landroid/os/SystemClock;->elapsedRealtime()J

    move-result-wide v0

    return-wide v0
.end method

.method public static hasConnectivity()Z
    .locals 1

    .line 52
    const/4 v0, 0x0

    return v0
.end method
