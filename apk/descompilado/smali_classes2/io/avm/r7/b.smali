.class public final Lio/avm/r7/b;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Landroid/view/View$OnLayoutChangeListener;


# instance fields
.field public final synthetic a:Lio/avm/r7/c;


# direct methods
.method public constructor <init>(Lio/avm/r7/c;)V
    .locals 0

    .line 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    .line 2
    .line 3
    .line 4
    iput-object p1, p0, Lio/avm/r7/b;->a:Lio/avm/r7/c;

    .line 5
    .line 6
    return-void
.end method


# virtual methods
.method public final onLayoutChange(Landroid/view/View;IIIIIIII)V
    .locals 0

    sub-int/2addr p4, p2

    sub-int/2addr p8, p6

    if-ne p4, p8, :cond_0

    sub-int/2addr p5, p3

    sub-int/2addr p9, p7

    if-eq p5, p9, :cond_1

    .line 1
    :cond_0
    iget-object p1, p0, Lio/avm/r7/b;->a:Lio/avm/r7/c;

    invoke-virtual {p1}, Lio/avm/r7/c;->h()V

    :cond_1
    return-void
.end method
