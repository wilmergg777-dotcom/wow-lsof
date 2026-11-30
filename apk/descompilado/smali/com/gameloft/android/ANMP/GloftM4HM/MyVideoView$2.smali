.class Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;
.super Ljava/lang/Object;
.source "MyVideoView.java"

# interfaces
.implements Landroid/media/MediaPlayer$OnPreparedListener;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->open(Ljava/lang/String;)Z
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;


# direct methods
.method constructor <init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010
        }
        names = {
            null
        }
    .end annotation

    .line 169
    iput-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onPrepared(Landroid/media/MediaPlayer;)V
    .locals 2

    .line 172
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    const/4 v1, 0x1

    invoke-static {v0, v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$602(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;Z)Z

    .line 173
    invoke-virtual {p1}, Landroid/media/MediaPlayer;->start()V

    .line 174
    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {p1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$200(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;

    move-result-object p1

    invoke-virtual {p1}, Ljava/util/ArrayList;->isEmpty()Z

    move-result p1

    if-nez p1, :cond_0

    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {p1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$500(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/os/Handler;

    move-result-object p1

    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$700(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/lang/Runnable;

    move-result-object v0

    invoke-virtual {p1, v0}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    .line 175
    :cond_0
    return-void
.end method
