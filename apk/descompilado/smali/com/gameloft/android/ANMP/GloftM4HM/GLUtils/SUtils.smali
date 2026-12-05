.class public final Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;
.super Ljava/lang/Object;
.source "SUtils.java"


# static fields
.field private static final NP_DATA:Ljava/lang/String; = "npData"

.field private static final NP_DEFAULT:Ljava/lang/String; = "npDefaultValue"

.field private static final NP_RESULT:Ljava/lang/String; = "npResult"

.field private static final NP_TYPE:Ljava/lang/String; = "npDataType"

.field private static final TAG:Ljava/lang/String; = "MC4"

.field private static sContext:Landroid/content/Context;


# direct methods
.method private constructor <init>()V
    .locals 0

    .line 25
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static CheckConnectionType()I
    .locals 2

    .line 160
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->activeCaps()Landroid/net/NetworkCapabilities;

    move-result-object v0

    .line 161
    if-nez v0, :cond_0

    const/4 v0, 0x0

    return v0

    .line 162
    :cond_0
    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Landroid/net/NetworkCapabilities;->hasTransport(I)Z

    move-result v0

    if-eqz v0, :cond_1

    goto :goto_0

    :cond_1
    const/16 v1, 0x9

    :goto_0
    return v1
.end method

.method public static GetApkPath()Ljava/lang/String;
    .locals 1

    .line 50
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    invoke-virtual {v0}, Landroid/content/Context;->getApplicationInfo()Landroid/content/pm/ApplicationInfo;

    move-result-object v0

    iget-object v0, v0, Landroid/content/pm/ApplicationInfo;->sourceDir:Ljava/lang/String;

    return-object v0
.end method

.method private static activeCaps()Landroid/net/NetworkCapabilities;
    .locals 3

    .line 170
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const/4 v1, 0x0

    if-nez v0, :cond_0

    return-object v1

    .line 171
    :cond_0
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const-string v2, "connectivity"

    invoke-virtual {v0, v2}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/net/ConnectivityManager;

    .line 172
    if-nez v0, :cond_1

    move-object v2, v1

    goto :goto_0

    :cond_1
    invoke-virtual {v0}, Landroid/net/ConnectivityManager;->getActiveNetwork()Landroid/net/Network;

    move-result-object v2

    .line 173
    :goto_0
    if-nez v2, :cond_2

    goto :goto_1

    :cond_2
    invoke-virtual {v0, v2}, Landroid/net/ConnectivityManager;->getNetworkCapabilities(Landroid/net/Network;)Landroid/net/NetworkCapabilities;

    move-result-object v1

    :goto_1
    return-object v1
.end method

.method public static getAssetAsString(Ljava/lang/String;)[B
    .locals 4

    .line 107
    :try_start_0
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    invoke-virtual {v0}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v0

    invoke-virtual {v0, p0}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object p0
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    .line 108
    :try_start_1
    new-instance v0, Ljava/io/ByteArrayOutputStream;

    invoke-direct {v0}, Ljava/io/ByteArrayOutputStream;-><init>()V

    .line 109
    const/16 v1, 0x4000

    new-array v1, v1, [B

    .line 110
    :goto_0
    invoke-virtual {p0, v1}, Ljava/io/InputStream;->read([B)I

    move-result v2

    if-lez v2, :cond_0

    const/4 v3, 0x0

    invoke-virtual {v0, v1, v3, v2}, Ljava/io/ByteArrayOutputStream;->write([BII)V

    goto :goto_0

    .line 111
    :cond_0
    invoke-virtual {v0}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B

    move-result-object v0
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_0

    .line 112
    if-eqz p0, :cond_1

    :try_start_2
    invoke-virtual {p0}, Ljava/io/InputStream;->close()V
    :try_end_2
    .catch Ljava/io/IOException; {:try_start_2 .. :try_end_2} :catch_0

    .line 111
    :cond_1
    return-object v0

    .line 107
    :catchall_0
    move-exception v0

    if-eqz p0, :cond_2

    :try_start_3
    invoke-virtual {p0}, Ljava/io/InputStream;->close()V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_1

    goto :goto_1

    :catchall_1
    move-exception p0

    :try_start_4
    invoke-virtual {v0, p0}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_2
    :goto_1
    throw v0
    :try_end_4
    .catch Ljava/io/IOException; {:try_start_4 .. :try_end_4} :catch_0

    .line 112
    :catch_0
    move-exception p0

    .line 113
    const/4 p0, 0x0

    return-object p0
.end method

.method public static getContext()Landroid/content/Context;
    .locals 1

    .line 35
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    return-object v0
.end method

.method public static getGLUID(Ljava/lang/String;)[I
    .locals 4

    .line 119
    const/4 v0, 0x4

    new-array v1, v0, [I

    .line 121
    :try_start_0
    const-string v2, "MD5"

    invoke-static {v2}, Ljava/security/MessageDigest;->getInstance(Ljava/lang/String;)Ljava/security/MessageDigest;

    move-result-object v2

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v3, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    const-string v3, "com.gameloft.android.ANMP.GloftM4HM"

    invoke-virtual {p0, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/String;->getBytes()[B

    move-result-object p0

    invoke-virtual {v2, p0}, Ljava/security/MessageDigest;->digest([B)[B

    move-result-object p0

    .line 122
    const/4 v2, 0x0

    :goto_0
    if-ge v2, v0, :cond_0

    mul-int/lit8 v3, v2, 0x4

    invoke-static {p0, v3}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->getInt([BI)I

    move-result v3

    aput v3, v1, v2
    :try_end_0
    .catch Ljava/security/NoSuchAlgorithmException; {:try_start_0 .. :try_end_0} :catch_0

    add-int/lit8 v2, v2, 0x1

    goto :goto_0

    .line 125
    :cond_0
    goto :goto_1

    .line 123
    :catch_0
    move-exception p0

    .line 124
    const-string p0, "MC4"

    const-string v0, "MD5 non disponibile"

    invoke-static {p0, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 126
    :goto_1
    return-object v1
.end method

.method public static getGameName()Ljava/lang/String;
    .locals 1

    .line 46
    const-string v0, "M4HM"

    return-object v0
.end method

.method public static getInjectedIGP()Ljava/lang/String;
    .locals 1

    .line 144
    const-string v0, ""

    return-object v0
.end method

.method public static getInjectedSerialKey()Ljava/lang/String;
    .locals 1

    .line 148
    const-string v0, ""

    return-object v0
.end method

.method public static getInt([BI)I
    .locals 2

    .line 130
    aget-byte v0, p0, p1

    and-int/lit16 v0, v0, 0xff

    shl-int/lit8 v0, v0, 0x18

    add-int/lit8 v1, p1, 0x1

    aget-byte v1, p0, v1

    and-int/lit16 v1, v1, 0xff

    shl-int/lit8 v1, v1, 0x10

    or-int/2addr v0, v1

    add-int/lit8 v1, p1, 0x2

    aget-byte v1, p0, v1

    and-int/lit16 v1, v1, 0xff

    shl-int/lit8 v1, v1, 0x8

    or-int/2addr v0, v1

    add-int/lit8 p1, p1, 0x3

    aget-byte p0, p0, p1

    and-int/lit16 p0, p0, 0xff

    or-int/2addr p0, v0

    return p0
.end method

.method public static getPackage()Ljava/lang/String;
    .locals 1

    .line 42
    const-string v0, "com.gameloft.android.ANMP.GloftM4HM"

    return-object v0
.end method

.method public static getPreferenceString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 3

    .line 64
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const-string v1, ""

    if-nez v0, :cond_0

    goto :goto_0

    :cond_0
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const/4 v2, 0x0

    invoke-virtual {v0, p1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object p1

    invoke-interface {p1, p0, v1}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    :goto_0
    return-object v1
.end method

.method public static getPreferenceString(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 2

    .line 68
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    if-nez v0, :cond_0

    goto :goto_0

    .line 69
    :cond_0
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const/4 v1, 0x0

    invoke-virtual {v0, p2, v1}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object p2

    invoke-interface {p2, p0, p1}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p1

    .line 68
    :goto_0
    return-object p1
.end method

.method public static getSDFolder()Ljava/lang/String;
    .locals 1

    .line 59
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MC4;->getSDFolder()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method public static getSaveFolder()Ljava/lang/String;
    .locals 1

    .line 55
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    if-nez v0, :cond_0

    const-string v0, ""

    goto :goto_0

    :cond_0
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    invoke-virtual {v0}, Landroid/content/Context;->getFilesDir()Ljava/io/File;

    move-result-object v0

    invoke-virtual {v0}, Ljava/io/File;->toString()Ljava/lang/String;

    move-result-object v0

    :goto_0
    return-object v0
.end method

.method public static hasConnectivity()I
    .locals 1

    .line 155
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->activeCaps()Landroid/net/NetworkCapabilities;

    move-result-object v0

    if-eqz v0, :cond_0

    const/4 v0, 0x1

    goto :goto_0

    :cond_0
    const/4 v0, 0x0

    :goto_0
    return v0
.end method

.method public static inGameVideoSetSkipEnabled(Z)V
    .locals 0

    .line 185
    return-void
.end method

.method public static initCheckConnectionType()I
    .locals 1

    .line 166
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->CheckConnectionType()I

    move-result v0

    return v0
.end method

.method public static nativeGetPreference(Landroid/os/Bundle;)Landroid/os/Bundle;
    .locals 5

    .line 93
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const-string v1, "npPrefName"

    invoke-virtual {p0, v1}, Landroid/os/Bundle;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    .line 94
    const-string v1, "npKey"

    invoke-virtual {p0, v1}, Landroid/os/Bundle;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    .line 95
    const-string v2, "npDataType"

    invoke-virtual {p0, v2}, Landroid/os/Bundle;->getInt(Ljava/lang/String;)I

    move-result v2

    const-string v3, "npDefaultValue"

    const-string v4, "npResult"

    packed-switch v2, :pswitch_data_0

    goto :goto_0

    .line 99
    :pswitch_0
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p0, v4, v0}, Landroid/os/Bundle;->putString(Ljava/lang/String;Ljava/lang/String;)V

    goto :goto_0

    .line 98
    :pswitch_1
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getBoolean(Ljava/lang/String;)Z

    move-result v2

    invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z

    move-result v0

    invoke-virtual {p0, v4, v0}, Landroid/os/Bundle;->putBoolean(Ljava/lang/String;Z)V

    goto :goto_0

    .line 97
    :pswitch_2
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getLong(Ljava/lang/String;)J

    move-result-wide v2

    invoke-interface {v0, v1, v2, v3}, Landroid/content/SharedPreferences;->getLong(Ljava/lang/String;J)J

    move-result-wide v0

    invoke-virtual {p0, v4, v0, v1}, Landroid/os/Bundle;->putLong(Ljava/lang/String;J)V

    goto :goto_0

    .line 96
    :pswitch_3
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getInt(Ljava/lang/String;)I

    move-result v2

    invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result v0

    invoke-virtual {p0, v4, v0}, Landroid/os/Bundle;->putInt(Ljava/lang/String;I)V

    .line 102
    :goto_0
    return-object p0

    nop

    :pswitch_data_0
    .packed-switch 0x0
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
    .end packed-switch
.end method

.method public static native nativeInit()V
.end method

.method public static nativeSetPreference(Landroid/os/Bundle;)V
    .locals 4

    .line 80
    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    const-string v1, "npPrefName"

    invoke-virtual {p0, v1}, Landroid/os/Bundle;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v0

    .line 81
    const-string v1, "npKey"

    invoke-virtual {p0, v1}, Landroid/os/Bundle;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    .line 82
    const-string v2, "npDataType"

    invoke-virtual {p0, v2}, Landroid/os/Bundle;->getInt(Ljava/lang/String;)I

    move-result v2

    const-string v3, "npData"

    packed-switch v2, :pswitch_data_0

    .line 87
    return-void

    .line 86
    :pswitch_0
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    invoke-interface {v0, v1, p0}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    goto :goto_0

    .line 85
    :pswitch_1
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getBoolean(Ljava/lang/String;)Z

    move-result p0

    invoke-interface {v0, v1, p0}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;

    goto :goto_0

    .line 84
    :pswitch_2
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getLong(Ljava/lang/String;)J

    move-result-wide v2

    invoke-interface {v0, v1, v2, v3}, Landroid/content/SharedPreferences$Editor;->putLong(Ljava/lang/String;J)Landroid/content/SharedPreferences$Editor;

    goto :goto_0

    .line 83
    :pswitch_3
    invoke-virtual {p0, v3}, Landroid/os/Bundle;->getInt(Ljava/lang/String;)I

    move-result p0

    invoke-interface {v0, v1, p0}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;

    .line 89
    :goto_0
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->commit()Z

    .line 90
    return-void

    :pswitch_data_0
    .packed-switch 0x0
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
    .end packed-switch
.end method

.method public static native onVideoFinished()V
.end method

.method public static playVideo(Ljava/lang/String;Z)Z
    .locals 0

    .line 180
    const/4 p0, 0x0

    return p0
.end method

.method public static release()V
    .locals 0

    .line 38
    return-void
.end method

.method public static retrieveBarrels()[I
    .locals 1

    .line 139
    const/4 v0, 0x4

    new-array v0, v0, [I

    return-object v0
.end method

.method public static setContext(Landroid/content/Context;)V
    .locals 0

    .line 31
    sput-object p0, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->sContext:Landroid/content/Context;

    .line 32
    return-void
.end method

.method public static shareInfo(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
    .locals 0

    .line 190
    return-void
.end method

.method public static showCantGoBackPopup(I)V
    .locals 0

    .line 187
    return-void
.end method

.method public static stopVideo()V
    .locals 0

    .line 183
    return-void
.end method
