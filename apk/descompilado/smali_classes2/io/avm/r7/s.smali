.class public final Lio/avm/r7/s;
.super Ljava/lang/Object;
.source "SourceFile"


# static fields
.field public static final a:Ljava/lang/String;

.field public static final b:Ljava/lang/String;

.field public static final c:Ljava/lang/String;

.field public static final d:Landroid/os/Handler;


# direct methods
.method static constructor <clinit>()V
    .locals 2

    .line 1
    const/4 v0, 0x6

    .line 2
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 3
    .line 4
    .line 5
    move-result-object v0

    .line 6
    sput-object v0, Lio/avm/r7/s;->a:Ljava/lang/String;

    .line 7
    .line 8
    const/16 v0, 0x10d

    .line 9
    .line 10
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 11
    .line 12
    .line 13
    move-result-object v0

    .line 14
    sput-object v0, Lio/avm/r7/s;->b:Ljava/lang/String;

    .line 15
    .line 16
    const/16 v0, 0x10e

    .line 17
    .line 18
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 19
    .line 20
    .line 21
    move-result-object v0

    .line 22
    sput-object v0, Lio/avm/r7/s;->c:Ljava/lang/String;

    .line 23
    .line 24
    new-instance v0, Landroid/os/Handler;

    .line 25
    .line 26
    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    .line 27
    .line 28
    .line 29
    move-result-object v1

    .line 30
    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    .line 31
    .line 32
    .line 33
    sput-object v0, Lio/avm/r7/s;->d:Landroid/os/Handler;

    .line 34
    .line 35
    return-void
.end method

.method public static synthetic a(Ljava/lang/String;)Ljava/lang/String;
    .locals 0

    .line 1
    invoke-static {p0}, Lio/avm/r7/s;->c(Ljava/lang/String;)Ljava/lang/String;

    .line 2
    .line 3
    .line 4
    move-result-object p0

    .line 5
    return-object p0
.end method

.method public static b()V
    .locals 2

    .line 1
    const/16 v0, 0x11c

    .line 2
    .line 3
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 4
    .line 5
    .line 6
    move-result-object v0

    .line 7
    sget-object v1, Lio/avm/r7/s;->a:Ljava/lang/String;

    .line 8
    .line 9
    invoke-static {v1, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 10
    .line 11
    .line 12
    sget-object v0, Lio/avm/r7/s;->d:Landroid/os/Handler;

    .line 13
    .line 14
    new-instance v1, Lio/avm/r7/r;

    .line 15
    .line 16
    invoke-direct {v1}, Ljava/lang/Object;-><init>()V

    .line 17
    .line 18
    .line 19
    invoke-virtual {v0, v1}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    .line 20
    .line 21
    .line 22
    return-void
.end method

.method private static c(Ljava/lang/String;)Ljava/lang/String;
    .locals 13

    .line 1
    new-instance v0, Ljava/net/URL;

    invoke-direct {v0, p0}, Ljava/net/URL;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0}, Ljava/net/URL;->openConnection()Ljava/net/URLConnection;

    move-result-object p0

    check-cast p0, Ljava/net/HttpURLConnection;

    const/16 v0, 0xdac

    invoke-virtual {p0, v0}, Ljava/net/URLConnection;->setConnectTimeout(I)V

    invoke-virtual {p0, v0}, Ljava/net/URLConnection;->setReadTimeout(I)V

    const/4 v0, 0x0

    invoke-virtual {p0, v0}, Ljava/net/HttpURLConnection;->setInstanceFollowRedirects(Z)V

    const/16 v1, 0x11d

    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v1

    const/16 v2, 0x11e

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {p0, v1, v2}, Ljava/net/URLConnection;->setRequestProperty(Ljava/lang/String;Ljava/lang/String;)V

    const/16 v1, 0x11f

    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v1

    const/16 v2, 0x120

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {p0, v1, v2}, Ljava/net/URLConnection;->setRequestProperty(Ljava/lang/String;Ljava/lang/String;)V

    :try_start_0
    invoke-virtual {p0}, Ljava/net/HttpURLConnection;->getResponseCode()I

    move-result v1

    const/16 v2, 0xc8

    if-ne v1, v2, :cond_6

    invoke-virtual {p0}, Ljava/net/URLConnection;->getContentLength()I

    move-result v1

    const/high16 v2, 0x10000

    if-gt v1, v2, :cond_5

    invoke-virtual {p0}, Ljava/net/URLConnection;->getInputStream()Ljava/io/InputStream;

    move-result-object v1
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    :try_start_1
    new-instance v3, Ljava/io/ByteArrayOutputStream;

    invoke-direct {v3}, Ljava/io/ByteArrayOutputStream;-><init>()V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_1

    const/16 v4, 0x1000

    :try_start_2
    new-array v4, v4, [B

    invoke-static {}, Ljava/lang/System;->nanoTime()J

    move-result-wide v5

    const-wide v7, 0x165a0bc00L

    add-long/2addr v5, v7

    :goto_0
    invoke-static {}, Ljava/lang/System;->nanoTime()J

    move-result-wide v7

    sub-long v7, v5, v7

    const-wide/16 v9, 0x0

    const/16 v11, 0x123

    cmp-long v12, v7, v9

    if-lez v12, :cond_3

    const-wide/32 v9, 0xf4240

    div-long/2addr v7, v9

    const-wide/16 v9, 0x1

    invoke-static {v9, v10, v7, v8}, Ljava/lang/Math;->max(JJ)J

    move-result-wide v7

    const-wide/16 v9, 0xdac

    invoke-static {v9, v10, v7, v8}, Ljava/lang/Math;->min(JJ)J

    move-result-wide v7

    long-to-int v8, v7

    invoke-virtual {p0, v8}, Ljava/net/URLConnection;->setReadTimeout(I)V

    invoke-virtual {v1, v4}, Ljava/io/InputStream;->read([B)I

    move-result v7

    invoke-static {}, Ljava/lang/System;->nanoTime()J

    move-result-wide v8

    cmp-long v10, v8, v5

    if-gtz v10, :cond_2

    const/4 v8, -0x1

    if-ne v7, v8, :cond_0

    const/16 v0, 0x125

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v3, v0}, Ljava/io/ByteArrayOutputStream;->toString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_2

    :try_start_3
    invoke-virtual {v3}, Ljava/io/ByteArrayOutputStream;->close()V
    :try_end_3
    .catchall {:try_start_3 .. :try_end_3} :catchall_1

    :try_start_4
    invoke-virtual {v1}, Ljava/io/InputStream;->close()V
    :try_end_4
    .catchall {:try_start_4 .. :try_end_4} :catchall_0

    invoke-virtual {p0}, Ljava/net/HttpURLConnection;->disconnect()V

    return-object v0

    :catchall_0
    move-exception v0

    goto :goto_5

    :catchall_1
    move-exception v0

    goto :goto_3

    :catchall_2
    move-exception v0

    goto :goto_1

    :cond_0
    :try_start_5
    invoke-virtual {v3}, Ljava/io/ByteArrayOutputStream;->size()I

    move-result v8

    add-int/2addr v8, v7

    if-gt v8, v2, :cond_1

    invoke-virtual {v3, v4, v0, v7}, Ljava/io/ByteArrayOutputStream;->write([BII)V

    goto :goto_0

    :cond_1
    new-instance v0, Ljava/lang/Exception;

    const/16 v2, 0x124

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-direct {v0, v2}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw v0

    :cond_2
    new-instance v0, Ljava/lang/Exception;

    invoke-static {v11}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-direct {v0, v2}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw v0

    :cond_3
    new-instance v0, Ljava/lang/Exception;

    invoke-static {v11}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-direct {v0, v2}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw v0
    :try_end_5
    .catchall {:try_start_5 .. :try_end_5} :catchall_2

    :goto_1
    :try_start_6
    invoke-virtual {v3}, Ljava/io/ByteArrayOutputStream;->close()V
    :try_end_6
    .catchall {:try_start_6 .. :try_end_6} :catchall_3

    goto :goto_2

    :catchall_3
    move-exception v2

    :try_start_7
    invoke-virtual {v0, v2}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :goto_2
    throw v0
    :try_end_7
    .catchall {:try_start_7 .. :try_end_7} :catchall_1

    :goto_3
    if-eqz v1, :cond_4

    :try_start_8
    invoke-virtual {v1}, Ljava/io/InputStream;->close()V
    :try_end_8
    .catchall {:try_start_8 .. :try_end_8} :catchall_4

    goto :goto_4

    :catchall_4
    move-exception v1

    :try_start_9
    invoke-virtual {v0, v1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_4
    :goto_4
    throw v0

    :cond_5
    new-instance v0, Ljava/lang/Exception;

    const/16 v1, 0x122

    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v1

    invoke-direct {v0, v1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw v0

    :cond_6
    new-instance v0, Ljava/lang/Exception;

    const/16 v1, 0x121

    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v1

    invoke-direct {v0, v1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw v0
    :try_end_9
    .catchall {:try_start_9 .. :try_end_9} :catchall_0

    :goto_5
    invoke-virtual {p0}, Ljava/net/HttpURLConnection;->disconnect()V

    throw v0
.end method

.method public static d(Lorg/json/JSONObject;Ljava/lang/String;I)V
    .locals 0

    .line 1
    invoke-virtual {p0, p1}, Lorg/json/JSONObject;->get(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object p0

    instance-of p1, p0, Ljava/lang/String;

    if-eqz p1, :cond_0

    check-cast p0, Ljava/lang/String;

    invoke-virtual {p0}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/String;->isEmpty()Z

    move-result p1

    if-nez p1, :cond_0

    invoke-virtual {p0}, Ljava/lang/String;->length()I

    move-result p0

    if-gt p0, p2, :cond_0

    return-void

    :cond_0
    new-instance p0, Ljava/lang/Exception;

    const/16 p1, 0x132

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-direct {p0, p1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0
.end method

.method public static e(Ljava/lang/String;)Lorg/json/JSONObject;
    .locals 9

    const/4 v0, 0x0

    const/4 v1, 0x0

    const/4 v2, 0x0

    const/4 v3, 0x0

    const/4 v4, 0x0

    .line 1
    :goto_0
    invoke-virtual {p0}, Ljava/lang/String;->length()I

    move-result v5

    if-ge v1, v5, :cond_c

    invoke-virtual {p0, v1}, Ljava/lang/String;->charAt(I)C

    move-result v5

    const/4 v6, 0x1

    const/16 v7, 0x22

    if-eqz v2, :cond_2

    if-eqz v4, :cond_0

    const/4 v4, 0x0

    goto :goto_3

    :cond_0
    const/16 v8, 0x5c

    if-ne v5, v8, :cond_1

    const/4 v4, 0x1

    goto :goto_3

    :cond_1
    if-ne v5, v7, :cond_a

    const/4 v2, 0x0

    goto :goto_3

    :cond_2
    if-ne v5, v7, :cond_3

    const/4 v2, 0x1

    goto :goto_3

    :cond_3
    const/16 v6, 0x7b

    if-eq v5, v6, :cond_9

    const/16 v6, 0x5b

    if-ne v5, v6, :cond_4

    goto :goto_2

    :cond_4
    const/16 v6, 0x7d

    if-eq v5, v6, :cond_7

    const/16 v6, 0x5d

    if-ne v5, v6, :cond_5

    goto :goto_1

    :cond_5
    const/16 v6, 0x27

    if-eq v5, v6, :cond_6

    const/16 v6, 0x2f

    if-eq v5, v6, :cond_6

    const/16 v6, 0x23

    if-eq v5, v6, :cond_6

    const/16 v6, 0x3b

    if-eq v5, v6, :cond_6

    const/16 v6, 0x3d

    if-eq v5, v6, :cond_6

    goto :goto_3

    :cond_6
    new-instance p0, Ljava/lang/Exception;

    const/16 v0, 0x135

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0

    :cond_7
    :goto_1
    add-int/lit8 v3, v3, -0x1

    if-ltz v3, :cond_8

    goto :goto_3

    :cond_8
    new-instance p0, Ljava/lang/Exception;

    const/16 v0, 0x134

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0

    :cond_9
    :goto_2
    add-int/lit8 v3, v3, 0x1

    const/16 v5, 0x10

    if-gt v3, v5, :cond_b

    :cond_a
    :goto_3
    add-int/lit8 v1, v1, 0x1

    goto :goto_0

    :cond_b
    new-instance p0, Ljava/lang/Exception;

    const/16 v0, 0x133

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0

    :cond_c
    if-nez v2, :cond_d

    if-nez v3, :cond_d

    .line 2
    :try_start_0
    new-instance v0, Lorg/json/JSONObject;

    invoke-direct {v0, p0}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    :try_end_0
    .catch Ljava/lang/StackOverflowError; {:try_start_0 .. :try_end_0} :catch_0

    return-object v0

    :catch_0
    new-instance p0, Ljava/lang/Exception;

    const/16 v0, 0x137

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0

    .line 3
    :cond_d
    new-instance p0, Ljava/lang/Exception;

    const/16 v0, 0x136

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0
.end method

.method public static f(Ljava/lang/String;)Landroid/net/Uri;
    .locals 3

    .line 1
    invoke-virtual {p0}, Ljava/lang/String;->length()I

    .line 2
    .line 3
    .line 4
    move-result v0

    .line 5
    const/16 v1, 0x800

    .line 6
    .line 7
    if-gt v0, v1, :cond_2

    .line 8
    .line 9
    new-instance v0, Ljava/net/URI;

    .line 10
    .line 11
    invoke-direct {v0, p0}, Ljava/net/URI;-><init>(Ljava/lang/String;)V

    .line 12
    .line 13
    .line 14
    invoke-virtual {v0}, Ljava/net/URI;->getRawAuthority()Ljava/lang/String;

    .line 15
    .line 16
    .line 17
    move-result-object p0

    .line 18
    const/16 v1, 0x139

    .line 19
    .line 20
    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 21
    .line 22
    .line 23
    move-result-object v1

    .line 24
    invoke-virtual {v0}, Ljava/net/URI;->getScheme()Ljava/lang/String;

    .line 25
    .line 26
    .line 27
    move-result-object v2

    .line 28
    invoke-virtual {v1, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    .line 29
    .line 30
    .line 31
    move-result v1

    .line 32
    if-eqz v1, :cond_1

    .line 33
    .line 34
    const/16 v1, 0x13a

    .line 35
    .line 36
    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 37
    .line 38
    .line 39
    move-result-object v1

    .line 40
    invoke-virtual {v1, p0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    .line 41
    .line 42
    .line 43
    move-result v1

    .line 44
    if-nez v1, :cond_0

    .line 45
    .line 46
    const/16 v1, 0x13b

    .line 47
    .line 48
    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 49
    .line 50
    .line 51
    move-result-object v1

    .line 52
    invoke-virtual {v1, p0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    .line 53
    .line 54
    .line 55
    move-result p0

    .line 56
    if-eqz p0, :cond_1

    .line 57
    .line 58
    :cond_0
    invoke-virtual {v0}, Ljava/net/URI;->toASCIIString()Ljava/lang/String;

    .line 59
    .line 60
    .line 61
    move-result-object p0

    .line 62
    invoke-static {p0}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;

    .line 63
    .line 64
    .line 65
    move-result-object p0

    .line 66
    return-object p0

    .line 67
    :cond_1
    new-instance p0, Ljava/lang/Exception;

    .line 68
    .line 69
    const/16 v0, 0x13c

    .line 70
    .line 71
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 72
    .line 73
    .line 74
    move-result-object v0

    .line 75
    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    .line 76
    .line 77
    .line 78
    throw p0

    .line 79
    :cond_2
    new-instance p0, Ljava/lang/Exception;

    .line 80
    .line 81
    const/16 v0, 0x138

    .line 82
    .line 83
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 84
    .line 85
    .line 86
    move-result-object v0

    .line 87
    invoke-direct {p0, v0}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    .line 88
    .line 89
    .line 90
    throw p0
.end method

.method public static g(Landroid/app/Activity;)V
    .locals 3

    .line 1
    if-nez p0, :cond_0

    .line 2
    .line 3
    sget-object p0, Lio/avm/r7/c;->q:Lio/avm/r7/c;

    .line 4
    .line 5
    goto :goto_0

    .line 6
    :cond_0
    sget-object v0, Lio/avm/r7/c;->q:Lio/avm/r7/c;

    .line 7
    .line 8
    iget-object v0, v0, Lio/avm/r7/c;->a:Landroid/os/Handler;

    .line 9
    .line 10
    new-instance v1, Lio/avm/r7/a;

    .line 11
    .line 12
    const/4 v2, 0x2

    .line 13
    invoke-direct {v1, p0, v2}, Lio/avm/r7/a;-><init>(Landroid/content/ComponentCallbacks;I)V

    .line 14
    .line 15
    .line 16
    invoke-virtual {v0, v1}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    .line 17
    .line 18
    .line 19
    :goto_0
    return-void
.end method

.method public static h(Lorg/json/JSONObject;Ljava/lang/String;)V
    .locals 6

    const/16 v0, 0x12b

    .line 1
    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p0, v0}, Lorg/json/JSONObject;->getInt(Ljava/lang/String;)I

    move-result v0

    const/4 v1, 0x1

    if-ne v0, v1, :cond_1

    const/16 v0, 0x12c

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    const/16 v2, 0x12d

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {p0, v2}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v0, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_1

    const/16 v0, 0x12e

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p0, v0}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p1

    if-eqz p1, :cond_1

    const/16 p1, 0x130

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p0, p1}, Lorg/json/JSONObject;->getLong(Ljava/lang/String;)J

    move-result-wide v2

    const-wide/16 v4, 0x0

    cmp-long p1, v2, v4

    if-lez p1, :cond_0

    const/4 p1, 0x2

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    const/16 v0, 0xbe

    invoke-static {p0, p1, v0}, Lio/avm/r7/s;->d(Lorg/json/JSONObject;Ljava/lang/String;I)V

    invoke-static {v1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    const/16 v0, 0x80

    invoke-static {p0, p1, v0}, Lio/avm/r7/s;->d(Lorg/json/JSONObject;Ljava/lang/String;I)V

    const/16 p1, 0x1b

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    const/16 v0, 0x3e8

    invoke-static {p0, p1, v0}, Lio/avm/r7/s;->d(Lorg/json/JSONObject;Ljava/lang/String;I)V

    const/16 p1, 0x10

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p0, p1}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    invoke-static {p0}, Lio/avm/r7/s;->f(Ljava/lang/String;)Landroid/net/Uri;

    return-void

    :cond_0
    new-instance p0, Ljava/lang/Exception;

    const/16 p1, 0x131

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-direct {p0, p1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0

    :cond_1
    new-instance p0, Ljava/lang/Exception;

    const/16 p1, 0x12f

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-direct {p0, p1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0
.end method

.method public static i(Ljava/lang/String;Ljava/lang/String;)Lorg/json/JSONObject;
    .locals 6

    .line 1
    invoke-virtual {p0}, Ljava/lang/String;->length()I

    move-result v0

    const/high16 v1, 0x10000

    if-gt v0, v1, :cond_1

    invoke-static {p0}, Lio/avm/r7/s;->e(Ljava/lang/String;)Lorg/json/JSONObject;

    move-result-object p0

    const/16 v0, 0x126

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p0, v0}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    const/4 v1, 0x2

    invoke-static {v0, v1}, Landroid/util/Base64;->decode(Ljava/lang/String;I)[B

    move-result-object v0

    const/16 v2, 0x127

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {p0, v2}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    invoke-static {p0, v1}, Landroid/util/Base64;->decode(Ljava/lang/String;I)[B

    move-result-object p0

    const/16 v2, 0x128

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-static {v2}, Ljava/security/Signature;->getInstance(Ljava/lang/String;)Ljava/security/Signature;

    move-result-object v2

    const/16 v3, 0x129

    invoke-static {v3}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v3

    invoke-static {v3}, Ljava/security/KeyFactory;->getInstance(Ljava/lang/String;)Ljava/security/KeyFactory;

    move-result-object v3

    new-instance v4, Ljava/security/spec/X509EncodedKeySpec;

    sget-object v5, Lio/avm/r7/o;->a:Ljava/lang/String;

    invoke-static {v5, v1}, Landroid/util/Base64;->decode(Ljava/lang/String;I)[B

    move-result-object v1

    invoke-direct {v4, v1}, Ljava/security/spec/X509EncodedKeySpec;-><init>([B)V

    invoke-virtual {v3, v4}, Ljava/security/KeyFactory;->generatePublic(Ljava/security/spec/KeySpec;)Ljava/security/PublicKey;

    move-result-object v1

    invoke-virtual {v2, v1}, Ljava/security/Signature;->initVerify(Ljava/security/PublicKey;)V

    invoke-virtual {v2, v0}, Ljava/security/Signature;->update([B)V

    invoke-virtual {v2, p0}, Ljava/security/Signature;->verify([B)Z

    move-result p0

    if-eqz p0, :cond_0

    new-instance p0, Ljava/lang/String;

    sget-object v1, Ljava/nio/charset/StandardCharsets;->UTF_8:Ljava/nio/charset/Charset;

    invoke-direct {p0, v0, v1}, Ljava/lang/String;-><init>([BLjava/nio/charset/Charset;)V

    invoke-static {p0}, Lio/avm/r7/s;->e(Ljava/lang/String;)Lorg/json/JSONObject;

    move-result-object p0

    invoke-static {p0, p1}, Lio/avm/r7/s;->h(Lorg/json/JSONObject;Ljava/lang/String;)V

    return-object p0

    :cond_0
    new-instance p0, Ljava/lang/Exception;

    const/16 p1, 0x12a

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-direct {p0, p1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0

    :cond_1
    new-instance p0, Ljava/lang/Exception;

    const/16 p1, 0x122

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-direct {p0, p1}, Ljava/lang/Exception;-><init>(Ljava/lang/String;)V

    throw p0
.end method
