.class public final Lcom/gameloft/android/ANMP/GloftM4HM/SendInfo;
.super Ljava/lang/Object;
.source "SendInfo.java"


# direct methods
.method private constructor <init>()V
    .locals 0

    .line 19
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static getDeviceNumberAPI()I
    .locals 1

    .line 60
    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    return v0
.end method

.method public static getGLDID()Ljava/lang/String;
    .locals 1

    .line 68
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/Device;->d1()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getGLUID()[J
    .locals 13

    .line 32
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/SendInfo;->gluid()[I

    move-result-object v0

    .line 33
    const/4 v1, 0x0

    aget v2, v0, v1

    int-to-long v2, v2

    const/4 v4, 0x1

    aget v5, v0, v4

    int-to-long v5, v5

    const/4 v7, 0x2

    aget v8, v0, v7

    int-to-long v8, v8

    const/4 v10, 0x3

    aget v0, v0, v10

    int-to-long v11, v0

    const/4 v0, 0x4

    new-array v0, v0, [J

    aput-wide v2, v0, v1

    aput-wide v5, v0, v4

    aput-wide v8, v0, v7

    aput-wide v11, v0, v10

    return-object v0
.end method

.method public static getGLUIDX86()[I
    .locals 1

    .line 37
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/SendInfo;->gluid()[I

    move-result-object v0

    return-object v0
.end method

.method public static getLocaleCountry()Ljava/lang/String;
    .locals 1

    .line 76
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getCountry()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getLocaleLanguage()Ljava/lang/String;
    .locals 1

    .line 80
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getMacAddress()Ljava/lang/String;
    .locals 1

    .line 88
    const-string v0, ""

    return-object v0
.end method

.method public static getManufacturerModel()Ljava/lang/String;
    .locals 2

    .line 84
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    sget-object v1, Landroid/os/Build;->MANUFACTURER:Ljava/lang/String;

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "_"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    sget-object v1, Landroid/os/Build;->MODEL:Ljava/lang/String;

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getManufacturerX86()I
    .locals 1

    .line 64
    const/4 v0, 0x0

    return v0
.end method

.method public static getPhoneCarrier()Ljava/lang/String;
    .locals 1

    .line 72
    const-string v0, ""

    return-object v0
.end method

.method public static getSDFolder()Ljava/lang/String;
    .locals 1

    .line 24
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->getSDFolder()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getSaveFolder()Ljava/lang/String;
    .locals 1

    .line 28
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->getSaveFolder()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method private static declared-synchronized gluid()[I
    .locals 10

    const-class v0, Lcom/gameloft/android/ANMP/GloftM4HM/SendInfo;

    monitor-enter v0

    .line 42
    :try_start_0
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->getContext()Landroid/content/Context;

    move-result-object v1

    const-string v2, "GLU"

    const/4 v3, 0x0

    invoke-virtual {v1, v2, v3}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v1

    .line 43
    const-string v2, "GLUIDA"

    const-string v4, "GLUIDB"

    const-string v5, "GLUIDC"

    const-string v6, "GLUIDD"

    filled-new-array {v2, v4, v5, v6}, [Ljava/lang/String;

    move-result-object v2

    .line 44
    const/4 v4, 0x4

    new-array v5, v4, [I

    .line 45
    aget-object v6, v2, v3

    invoke-interface {v1, v6}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result v6

    if-eqz v6, :cond_1

    .line 46
    nop

    :goto_0
    if-ge v3, v4, :cond_0

    aget-object v6, v2, v3

    const-wide/16 v7, 0x0

    invoke-interface {v1, v6, v7, v8}, Landroid/content/SharedPreferences;->getLong(Ljava/lang/String;J)J

    move-result-wide v6

    long-to-int v6, v6

    aput v6, v5, v3
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    add-int/lit8 v3, v3, 0x1

    goto :goto_0

    .line 47
    :cond_0
    monitor-exit v0

    return-object v5

    .line 49
    :cond_1
    :try_start_1
    new-instance v6, Ljava/util/Random;

    invoke-direct {v6}, Ljava/util/Random;-><init>()V

    .line 50
    invoke-interface {v1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v1

    .line 51
    nop

    :goto_1
    if-ge v3, v4, :cond_2

    .line 52
    invoke-virtual {v6}, Ljava/util/Random;->nextInt()I

    move-result v7

    const v8, 0x7fffffff

    and-int/2addr v7, v8

    aput v7, v5, v3

    .line 53
    aget-object v7, v2, v3

    aget v8, v5, v3

    int-to-long v8, v8

    invoke-interface {v1, v7, v8, v9}, Landroid/content/SharedPreferences$Editor;->putLong(Ljava/lang/String;J)Landroid/content/SharedPreferences$Editor;

    .line 51
    add-int/lit8 v3, v3, 0x1

    goto :goto_1

    .line 55
    :cond_2
    invoke-interface {v1}, Landroid/content/SharedPreferences$Editor;->apply()V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_0

    .line 56
    monitor-exit v0

    return-object v5

    .line 41
    :catchall_0
    move-exception v1

    :try_start_2
    monitor-exit v0
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_0

    throw v1
.end method

.method public static native initMethods()V
.end method
