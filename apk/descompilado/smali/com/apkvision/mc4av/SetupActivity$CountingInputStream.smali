.class final Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;
.super Ljava/io/InputStream;
.source "SetupActivity.java"


# annotations
.annotation system Ldalvik/annotation/EnclosingClass;
    value = Lcom/apkvision/mc4av/SetupActivity;
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x1a
    name = "CountingInputStream"
.end annotation


# instance fields
.field count:J

.field private final in:Ljava/io/InputStream;


# direct methods
.method constructor <init>(Ljava/io/InputStream;)V
    .locals 0

    .line 203
    invoke-direct {p0}, Ljava/io/InputStream;-><init>()V

    .line 204
    iput-object p1, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->in:Ljava/io/InputStream;

    .line 205
    return-void
.end method


# virtual methods
.method public close()V
    .locals 1
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 223
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->in:Ljava/io/InputStream;

    invoke-virtual {v0}, Ljava/io/InputStream;->close()V

    .line 224
    return-void
.end method

.method public read()I
    .locals 5
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 209
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->in:Ljava/io/InputStream;

    invoke-virtual {v0}, Ljava/io/InputStream;->read()I

    move-result v0

    .line 210
    if-ltz v0, :cond_0

    iget-wide v1, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->count:J

    const-wide/16 v3, 0x1

    add-long/2addr v1, v3

    iput-wide v1, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->count:J

    .line 211
    :cond_0
    return v0
.end method

.method public read([BII)I
    .locals 2
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 216
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->in:Ljava/io/InputStream;

    invoke-virtual {v0, p1, p2, p3}, Ljava/io/InputStream;->read([BII)I

    move-result p1

    .line 217
    if-lez p1, :cond_0

    iget-wide p2, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->count:J

    int-to-long v0, p1

    add-long/2addr p2, v0

    iput-wide p2, p0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->count:J

    .line 218
    :cond_0
    return p1
.end method
