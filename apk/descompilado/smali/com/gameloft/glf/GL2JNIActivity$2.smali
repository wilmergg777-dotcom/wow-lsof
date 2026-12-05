.class Lcom/gameloft/glf/GL2JNIActivity$2;
.super Ljava/lang/Object;
.source "GL2JNIActivity.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/glf/GL2JNIActivity;->createView()V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/gameloft/glf/GL2JNIActivity;


# direct methods
.method constructor <init>(Lcom/gameloft/glf/GL2JNIActivity;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010
        }
        names = {
            null
        }
    .end annotation

    .line 141
    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIActivity$2;->this$0:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 4

    .line 144
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    if-eqz v0, :cond_0

    return-void

    .line 145
    :cond_0
    new-instance v0, Lcom/gameloft/glf/GL2JNIView;

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIActivity$2;->this$0:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-direct {v0, v1}, Lcom/gameloft/glf/GL2JNIView;-><init>(Landroid/content/Context;)V

    sput-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    .line 146
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->sRoot:Landroid/widget/FrameLayout;

    sget-object v1, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    new-instance v2, Landroid/widget/FrameLayout$LayoutParams;

    const/4 v3, -0x1

    invoke-direct {v2, v3, v3}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v0, v1, v2}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 148
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIView;->requestFocus()Z

    .line 149
    return-void
.end method
