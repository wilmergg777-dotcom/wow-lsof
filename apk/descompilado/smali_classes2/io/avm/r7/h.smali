.class public final Lio/avm/r7/h;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field public final synthetic a:I

.field public final synthetic b:Z

.field public final synthetic c:Lio/avm/r7/k;


# direct methods
.method public synthetic constructor <init>(Lio/avm/r7/k;ZI)V
    .locals 0

    .line 1
    iput p3, p0, Lio/avm/r7/h;->a:I

    iput-object p1, p0, Lio/avm/r7/h;->c:Lio/avm/r7/k;

    iput-boolean p2, p0, Lio/avm/r7/h;->b:Z

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public final onClick(Landroid/view/View;)V
    .locals 9

    iget p1, p0, Lio/avm/r7/h;->a:I

    packed-switch p1, :pswitch_data_0

    .line 1
    iget-object p1, p0, Lio/avm/r7/h;->c:Lio/avm/r7/k;

    iget-object p1, p1, Lio/avm/r7/k;->b:Lio/avm/r7/c;

    .line 2
    iget-boolean v0, p0, Lio/avm/r7/h;->b:Z

    xor-int/lit8 v0, v0, 0x1

    invoke-virtual {p1, v0}, Lio/avm/r7/c;->d(Z)V

    return-void

    :pswitch_0
    const/4 p1, 0x0

    const/4 v0, 0x0

    .line 3
    iget-boolean v1, p0, Lio/avm/r7/h;->b:Z

    const/16 v2, 0xa

    const/4 v3, 0x1

    iget-object v4, p0, Lio/avm/r7/h;->c:Lio/avm/r7/k;

    if-eqz v1, :cond_1

    .line 4
    iget-object v1, v4, Lio/avm/r7/k;->b:Lio/avm/r7/c;

    .line 5
    iget-object v4, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    if-eqz v4, :cond_3

    .line 6
    iget-object v4, v1, Lio/avm/r7/c;->g:Landroid/content/SharedPreferences;

    if-nez v4, :cond_0

    goto/16 :goto_0

    :cond_0
    invoke-interface {v4}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v4

    const/4 v5, 0x5

    invoke-static {v5}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v5

    iget-object v6, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    invoke-static {v3}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v7

    invoke-virtual {v6, v7}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v6

    invoke-interface {v4, v5, v6}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object v4

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-interface {v4, v2}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object v2

    const/4 v4, 0x4

    invoke-static {v4}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v4

    invoke-interface {v2, v4}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object v2

    invoke-interface {v2}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 7
    iput-object v0, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    iput-boolean p1, v1, Lio/avm/r7/c;->j:Z

    iput-boolean v3, v1, Lio/avm/r7/c;->k:Z

    invoke-virtual {v1}, Lio/avm/r7/c;->e()V

    goto/16 :goto_0

    .line 8
    :cond_1
    iget-object v1, v4, Lio/avm/r7/k;->b:Lio/avm/r7/c;

    .line 9
    iget-object v4, v1, Lio/avm/r7/c;->c:Ljava/lang/ref/WeakReference;

    .line 10
    invoke-virtual {v4}, Ljava/lang/ref/Reference;->get()Ljava/lang/Object;

    move-result-object v4

    check-cast v4, Landroid/app/Activity;

    if-eqz v4, :cond_3

    iget-object v5, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    if-nez v5, :cond_2

    goto :goto_0

    :cond_2
    :try_start_0
    new-instance v5, Landroid/content/Intent;

    const-string v6, "android.intent.action.VIEW"

    iget-object v7, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    const/16 v8, 0x10

    invoke-static {v8}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v8

    invoke-virtual {v7, v8}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v7

    invoke-static {v7}, Lio/avm/r7/s;->f(Ljava/lang/String;)Landroid/net/Uri;

    move-result-object v7

    invoke-direct {v5, v6, v7}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V

    const-string v6, "android.intent.category.BROWSABLE"

    invoke-virtual {v5, v6}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;

    invoke-virtual {v4, v5}, Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V

    iget-object v4, v1, Lio/avm/r7/c;->g:Landroid/content/SharedPreferences;

    invoke-interface {v4}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v4

    const/16 v5, 0x8

    invoke-static {v5}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v5

    iget-object v6, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    invoke-static {v3}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v7

    invoke-virtual {v6, v7}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v6

    invoke-interface {v4, v5, v6}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object v4

    const/16 v5, 0x9

    invoke-static {v5}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v5

    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v6

    invoke-interface {v4, v5, v6, v7}, Landroid/content/SharedPreferences$Editor;->putLong(Ljava/lang/String;J)Landroid/content/SharedPreferences$Editor;

    move-result-object v4

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-interface {v4, v2}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object v2

    invoke-interface {v2}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 11
    iput-object v0, v1, Lio/avm/r7/c;->f:Lorg/json/JSONObject;

    iput-boolean p1, v1, Lio/avm/r7/c;->j:Z

    iput-boolean v3, v1, Lio/avm/r7/c;->k:Z

    invoke-virtual {v1}, Lio/avm/r7/c;->e()V
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    goto :goto_0

    :catch_0
    const/4 p1, 0x6

    .line 12
    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    const/16 v0, 0x11

    invoke-static {v0}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v0

    invoke-static {p1, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    :cond_3
    :goto_0
    return-void

    :pswitch_data_0
    .packed-switch 0x0
        :pswitch_0
    .end packed-switch
.end method
